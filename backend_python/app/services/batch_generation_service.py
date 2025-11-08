"""
批量生成服务（含多智能体系统）
"""
import asyncio
from typing import List, Dict, Callable
from ..models.batch_task import BatchTaskModel, BatchTaskItemModel
from ..models.video import VideoModel
from ..models.credits import CreditsModel
from .gemini_service import gemini_service
from .sora_service import sora_service
from .nano_banana_service import nano_banana_service


class BatchGenerationService:
    """批量生成服务类"""
    
    VIDEO_GENERATION_COST_BATCH = 9  # 批量生成单价
    
    async def create_batch_task_1_to_n(
        self,
        user_id: int,
        task_name: str,
        base_prompt: str,
        base_image_url: str,
        count: int,
        aspect_ratio: str = "9:16",
        duration: int = 15,
        product_category: str = None
    ) -> dict:
        """
        创建1:N批量任务（单素材批量营销）
        
        Args:
            user_id: 用户ID
            task_name: 任务名称
            base_prompt: 基础提示词
            base_image_url: 基础图片URL
            count: 生成数量
            aspect_ratio: 视频比例
            duration: 视频时长
            product_category: 产品类别（用于智能生成营销角度）
        
        Returns:
            批量任务信息
        """
        # 计算积分消耗
        total_cost = count * self.VIDEO_GENERATION_COST_BATCH
        
        # 检查积分
        has_enough = await CreditsModel.has_enough_credits(user_id, total_cost)
        if not has_enough:
            current_balance = await CreditsModel.get_balance(user_id)
            raise Exception(f"积分不足。当前：{current_balance}，需要：{total_cost}")
        
        # 扣除积分
        await CreditsModel.deduct_credits(
            user_id,
            total_cost,
            f"批量任务：{task_name}"
        )
        
        # 创建批量任务
        batch_task = await BatchTaskModel.create(
            user_id=user_id,
            task_name=task_name,
            mode="1:N",
            total_count=count,
            credits_consumed=total_cost,
            aspect_ratio=aspect_ratio,
            duration=duration
        )
        
        # 🤖 多智能体系统 - 生成营销角度
        print(f"\n🤖 多智能体系统启动 - 任务ID: {batch_task['id']}")
        print(f"📊 模式: 1:N (单素材批量营销)")
        print(f"🎯 目标数量: {count}")
        
        marketing_angles = await gemini_service.generate_marketing_angles(
            product_description=base_prompt,
            count=count
        )
        
        # 创建任务项
        items = []
        for i, angle in enumerate(marketing_angles):
            items.append({
                'batch_task_id': batch_task['id'],
                'item_index': i,
                'prompt': angle['prompt'],
                'image_url': base_image_url,
                'marketing_angle': angle['angle']
            })
        
        await BatchTaskItemModel.create_batch(items)
        
        # 启动后台生成任务
        asyncio.create_task(self._process_batch_task(batch_task['id'], user_id))
        
        return batch_task
    
    async def create_batch_task_n_to_n(
        self,
        user_id: int,
        task_name: str,
        items: List[Dict[str, str]],
        aspect_ratio: str = "9:16",
        duration: int = 15
    ) -> dict:
        """
        创建N:N批量任务（多素材一一对应）
        
        Args:
            user_id: 用户ID
            task_name: 任务名称
            items: 任务项列表 [{"prompt": "...", "imageUrl": "..."}, ...]
            aspect_ratio: 视频比例
            duration: 视频时长
        
        Returns:
            批量任务信息
        """
        count = len(items)
        total_cost = count * self.VIDEO_GENERATION_COST_BATCH
        
        # 检查积分
        has_enough = await CreditsModel.has_enough_credits(user_id, total_cost)
        if not has_enough:
            current_balance = await CreditsModel.get_balance(user_id)
            raise Exception(f"积分不足。当前：{current_balance}，需要：{total_cost}")
        
        # 扣除积分
        await CreditsModel.deduct_credits(
            user_id,
            total_cost,
            f"批量任务：{task_name}"
        )
        
        # 创建批量任务
        batch_task = await BatchTaskModel.create(
            user_id=user_id,
            task_name=task_name,
            mode="N:N",
            total_count=count,
            credits_consumed=total_cost,
            aspect_ratio=aspect_ratio,
            duration=duration
        )
        
        print(f"\n📦 批量任务创建 - 任务ID: {batch_task['id']}")
        print(f"📊 模式: N:N (多素材一一对应)")
        print(f"🎯 目标数量: {count}")
        
        # 创建任务项（使用Gemini优化每个提示词）
        task_items = []
        for i, item in enumerate(items):
            # Gemini优化提示词
            optimized_prompt = await gemini_service.optimize_prompt(
                prompt=item['prompt'],
                image_url=item.get('imageUrl')
            )
            
            task_items.append({
                'batch_task_id': batch_task['id'],
                'item_index': i,
                'prompt': optimized_prompt,
                'image_url': item.get('imageUrl')
            })
        
        await BatchTaskItemModel.create_batch(task_items)
        
        # 启动后台生成任务
        asyncio.create_task(self._process_batch_task(batch_task['id'], user_id))
        
        return batch_task
    
    async def _process_batch_task(self, batch_task_id: int, user_id: int):
        """
        后台处理批量任务（异步执行）
        """
        try:
            # 更新任务状态为运行中
            await BatchTaskModel.update_status(batch_task_id, 'running', progress=0)
            
            # 获取所有任务项
            items = await BatchTaskItemModel.find_by_batch_task_id(batch_task_id)
            batch_task = await BatchTaskModel.find_by_id(batch_task_id)
            
            print(f"\n🚀 开始处理批量任务 {batch_task_id}")
            print(f"📊 总数: {len(items)} 个视频")
            
            # 并发生成（最多同时3个）
            semaphore = asyncio.Semaphore(3)
            
            async def process_single_item(item):
                async with semaphore:
                    try:
                        # 创建视频记录
                        video = await VideoModel.create(
                            user_id=user_id,
                            prompt=item['prompt'],
                            reference_image_url=item['image_url'],
                            aspect_ratio=batch_task['aspect_ratio'],
                            duration=batch_task['duration']
                        )
                        
                        # 更新video的batch信息
                        await VideoModel.update_status(
                            video['id'],
                            'pending',
                            0
                        )
                        
                        # 调用Sora生成
                        async def progress_callback(progress_data):
                            await VideoModel.update_status(
                                video['id'],
                                progress_data['status'],
                                progress_data['progress'],
                                video_url=progress_data.get('results', [{}])[0].get('url') if progress_data.get('results') else None,
                                task_id=progress_data.get('id'),
                                failure_reason=progress_data.get('failure_reason'),
                                error_message=progress_data.get('error')
                            )
                        
                        await sora_service.generate_video(
                            {
                                "prompt": item['prompt'],
                                "url": item['image_url'],
                                "aspectRatio": batch_task['aspect_ratio'],
                                "duration": batch_task['duration'],
                                "size": "large"
                            },
                            progress_callback
                        )
                        
                        # 更新任务项状态
                        await BatchTaskItemModel.update_status(
                            item['id'],
                            'succeeded',
                            video_id=video['id']
                        )
                        
                        # 增加完成数
                        await BatchTaskModel.increment_completed(batch_task_id)
                        
                        print(f"✅ 批量任务 {batch_task_id} - 项目 {item['item_index']} 完成")
                        
                    except Exception as e:
                        print(f"❌ 批量任务 {batch_task_id} - 项目 {item['item_index']} 失败: {e}")
                        await BatchTaskItemModel.update_status(
                            item['id'],
                            'failed',
                            error_message=str(e)
                        )
                        await BatchTaskModel.increment_failed(batch_task_id)
            
            # 并发处理所有项目
            await asyncio.gather(*[process_single_item(item) for item in items])
            
            # 更新批量任务状态为完成
            batch_task = await BatchTaskModel.find_by_id(batch_task_id)
            if batch_task['completed_count'] + batch_task['failed_count'] == batch_task['total_count']:
                status = 'completed' if batch_task['completed_count'] > 0 else 'failed'
                await BatchTaskModel.update_status(batch_task_id, status, progress=100)
                print(f"\n🎉 批量任务 {batch_task_id} 全部完成!")
                print(f"   成功: {batch_task['completed_count']}")
                print(f"   失败: {batch_task['failed_count']}")
        
        except Exception as e:
            print(f"❌ 批量任务 {batch_task_id} 处理失败: {e}")
            await BatchTaskModel.update_status(batch_task_id, 'failed', progress=0)
            
            # 退还积分
            try:
                batch_task = await BatchTaskModel.find_by_id(batch_task_id)
                await CreditsModel.add_credits(
                    user_id,
                    batch_task['credits_consumed'],
                    f"批量任务失败退款 - 任务 #{batch_task_id}",
                    'reward'
                )
            except:
                pass


# 创建全局实例
batch_generation_service = BatchGenerationService()

