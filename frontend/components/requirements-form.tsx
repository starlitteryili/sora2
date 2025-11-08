'use client'

import { useState } from 'react'
import { cn } from '@/lib/utils'
import { Check, ChevronDown, HelpCircle } from 'lucide-react'

export interface RequirementField {
  id: string
  label: string
  value: string | number | null
  options?: string[]
  type?: 'select' | 'text' | 'number'
  required: boolean
  question: string
}

interface RequirementsFormProps {
  fields: RequirementField[]
  onUpdate: (fieldId: string, value: any) => void
  onSubmit: () => void
  className?: string
}

export function RequirementsForm({
  fields,
  onUpdate,
  onSubmit,
  className
}: RequirementsFormProps) {
  const [expandedField, setExpandedField] = useState<string | null>(null)
  
  const allRequiredFilled = fields
    .filter(f => f.required)
    .every(f => f.value !== null && f.value !== '')
  
  return (
    <div className={cn('space-y-4', className)}>
      {/* 表单字段 */}
      {fields.map((field) => (
        <div key={field.id} className="space-y-2">
          {/* 字段标签 */}
          <div className="flex items-center justify-between">
            <label className="text-sm font-medium text-foreground flex items-center gap-2">
              {field.label}
              {field.required && <span className="text-red-500">*</span>}
              
              {/* 提示信息 */}
              <button
                onClick={() => setExpandedField(expandedField === field.id ? null : field.id)}
                className="text-muted-foreground/70 hover:text-muted-foreground transition-colors"
              >
                <HelpCircle className="h-3.5 w-3.5" />
              </button>
            </label>
            
            {/* 已填写标记 */}
            {field.value && (
              <Check className="h-4 w-4 text-green-500" />
            )}
          </div>
          
          {/* 提示问题 */}
          {expandedField === field.id && (
            <div className="text-xs text-muted-foreground bg-muted/50 p-3 rounded-lg border border-foreground/10 animate-in slide-in-from-top-2 fade-in duration-200">
              {field.question}
            </div>
          )}
          
          {/* 输入控件 */}
          {field.options ? (
            // 选择器
            <div className="relative">
              <select
                value={field.value as string || ''}
                onChange={(e) => onUpdate(field.id, e.target.value)}
                className="w-full bg-background border border-foreground/20 rounded-lg px-4 py-2.5 text-sm appearance-none cursor-pointer hover:border-foreground/40 focus:outline-none focus:border-primary transition-colors"
              >
                <option value="">请选择...</option>
                {field.options.map((option) => (
                  <option key={option} value={option}>
                    {option}
                  </option>
                ))}
              </select>
              <ChevronDown className="absolute right-3 top-1/2 -translate-y-1/2 h-4 w-4 text-muted-foreground pointer-events-none" />
            </div>
          ) : field.type === 'number' ? (
            // 数字输入
            <input
              type="number"
              value={field.value as number || ''}
              onChange={(e) => onUpdate(field.id, parseInt(e.target.value) || null)}
              className="w-full bg-background border border-foreground/20 rounded-lg px-4 py-2.5 text-sm hover:border-foreground/40 focus:outline-none focus:border-primary transition-colors"
              placeholder="请输入..."
            />
          ) : (
            // 文本输入
            <textarea
              value={field.value as string || ''}
              onChange={(e) => onUpdate(field.id, e.target.value)}
              rows={3}
              className="w-full bg-background border border-foreground/20 rounded-lg px-4 py-2.5 text-sm resize-none hover:border-foreground/40 focus:outline-none focus:border-primary transition-colors"
              placeholder="请输入..."
            />
          )}
        </div>
      ))}
      
      {/* 提交按钮 */}
      <div className="pt-4 border-t border-foreground/10">
        <button
          onClick={onSubmit}
          disabled={!allRequiredFilled}
          className={cn(
            "w-full py-3 rounded-lg font-medium transition-all",
            allRequiredFilled
              ? "bg-gradient-to-r from-purple-500 to-pink-500 hover:from-purple-600 hover:to-pink-600 text-white shadow-lg hover:shadow-xl"
              : "bg-muted text-muted-foreground cursor-not-allowed"
          )}
        >
          {allRequiredFilled ? '确认需求' : '请填写必填项'}
        </button>
      </div>
    </div>
  )
}



