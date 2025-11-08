"""
邮件服务
"""
import aiosmtplib
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from ..config.settings import get_settings

settings = get_settings()


class EmailService:
    """邮件服务类"""
    
    @staticmethod
    async def send_verification_code(email: str, code: str) -> None:
        """发送验证码邮件"""
        subject = "【流光艺境】您的验证码"
        
        html_content = f"""
        <!DOCTYPE html>
        <html>
        <head>
            <meta charset="UTF-8">
            <style>
                body {{ font-family: Arial, sans-serif; line-height: 1.6; color: #333; }}
                .container {{ max-width: 600px; margin: 0 auto; padding: 20px; }}
                .header {{ background: linear-gradient(135deg, #667eea 0%, #764ba2 100%); 
                           color: white; padding: 30px; text-align: center; border-radius: 10px 10px 0 0; }}
                .content {{ background: #f9f9f9; padding: 30px; }}
                .code {{ font-size: 32px; font-weight: bold; color: #667eea; 
                        letter-spacing: 5px; text-align: center; margin: 20px 0; 
                        padding: 20px; background: white; border-radius: 8px; }}
                .footer {{ text-align: center; padding: 20px; color: #999; font-size: 12px; }}
            </style>
        </head>
        <body>
            <div class="container">
                <div class="header">
                    <h1>✨ 流光艺境 LumiArt</h1>
                    <p>AI视频生成平台</p>
                </div>
                <div class="content">
                    <p>您好，</p>
                    <p>您正在使用流光艺境的服务，您的验证码是：</p>
                    <div class="code">{code}</div>
                    <p>验证码有效期为 <strong>5分钟</strong>，请尽快使用。</p>
                    <p>如果这不是您本人的操作，请忽略此邮件。</p>
                </div>
                <div class="footer">
                    <p>© 2024 流光艺境 LumiArt. All rights reserved.</p>
                    <p>这是一封自动发送的邮件，请勿回复。</p>
                </div>
            </div>
        </body>
        </html>
        """
        
        # 创建邮件
        message = MIMEMultipart("alternative")
        message["Subject"] = subject
        message["From"] = settings.EMAIL_FROM or settings.SMTP_USER
        message["To"] = email
        
        # 添加HTML内容
        html_part = MIMEText(html_content, "html", "utf-8")
        message.attach(html_part)
        
        # 发送邮件
        try:
            # 使用SMTP配置发送邮件
            await aiosmtplib.send(
                message,
                hostname=settings.SMTP_HOST,
                port=settings.SMTP_PORT,
                start_tls=settings.SMTP_SECURE.lower() != "true",  # false表示使用STARTTLS
                username=settings.SMTP_USER,
                password=settings.SMTP_PASSWORD
            )
            
            print(f"✅ 验证码邮件已发送到: {email}")
        except Exception as e:
            print(f"❌ 发送邮件失败: {e}")
            raise Exception(f"发送邮件失败: {str(e)}")


# 创建全局实例
email_service = EmailService()

