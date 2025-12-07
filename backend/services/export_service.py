"""
导出服务 - 支持多种格式导出辩论记录
"""
import io
from datetime import datetime
from typing import Dict, List
from PIL import Image, ImageDraw, ImageFont


class ExportService:
    """导出服务类"""
    
    @staticmethod
    def export_to_txt(debate_data: Dict) -> str:
        """导出为TXT格式"""
        lines = []
        lines.append("=" * 60)
        lines.append(f"辩论主题: {debate_data['topic']}")
        lines.append("=" * 60)
        lines.append(f"时间: {debate_data.get('timestamp', '')}")
        lines.append(f"正方: {debate_data['pro_side']['model_info']}")
        lines.append(f"反方: {debate_data['con_side']['model_info']}")
        lines.append(f"轮次: {debate_data.get('max_rounds', 0)}轮")
        lines.append("=" * 60)
        lines.append("")
        
        for msg in debate_data['messages']:
            speaker = "正方" if msg['speaker'] == 'pro' else "反方"
            lines.append(f"【{speaker} - 第{msg['round']}轮】")
            lines.append(msg['content'])
            lines.append("")
            lines.append("-" * 60)
            lines.append("")
        
        return "\n".join(lines)
    
    @staticmethod
    def export_to_md(debate_data: Dict) -> str:
        """导出为Markdown格式"""
        lines = []
        lines.append(f"# {debate_data['topic']}")
        lines.append("")
        lines.append(f"**时间**: {debate_data.get('timestamp', '')}")
        lines.append(f"**正方**: {debate_data['pro_side']['model_info']}")
        lines.append(f"**反方**: {debate_data['con_side']['model_info']}")
        lines.append(f"**轮次**: {debate_data.get('max_rounds', 0)}轮")
        lines.append("")
        lines.append("---")
        lines.append("")
        
        for msg in debate_data['messages']:
            speaker = "正方" if msg['speaker'] == 'pro' else "反方"
            icon = "🔵" if msg['speaker'] == 'pro' else "🔴"
            lines.append(f"## {icon} {speaker} - 第{msg['round']}轮")
            lines.append("")
            lines.append(msg['content'])
            lines.append("")
        
        return "\n".join(lines)
    
    
    @staticmethod
    def export_to_image(debate_data: Dict, format: str = 'PNG') -> bytes:
        """导出为图片格式（PNG/JPG）"""
        # 设置图片参数
        width = 1200
        padding = 50
        content_width = width - padding * 2
        
        # 尝试使用系统字体
        try:
            title_font = ImageFont.truetype("msyh.ttc", 28)
            header_font = ImageFont.truetype("msyh.ttc", 16)
            content_font = ImageFont.truetype("msyh.ttc", 14)
            meta_font = ImageFont.truetype("msyh.ttc", 13)
        except:
            try:
                title_font = ImageFont.truetype("simsun.ttc", 28)
                header_font = ImageFont.truetype("simsun.ttc", 16)
                content_font = ImageFont.truetype("simsun.ttc", 14)
                meta_font = ImageFont.truetype("simsun.ttc", 13)
            except:
                title_font = ImageFont.load_default()
                header_font = ImageFont.load_default()
                content_font = ImageFont.load_default()
                meta_font = ImageFont.load_default()
        
        # 辅助函数：将文本分行
        def wrap_text(text, font, max_width, draw_obj):
            """将文本按指定宽度分行"""
            lines = []
            current_line = ""
            
            for char in text:
                test_line = current_line + char
                bbox = draw_obj.textbbox((0, 0), test_line, font=font)
                text_width = bbox[2] - bbox[0]
                
                if text_width <= max_width:
                    current_line = test_line
                else:
                    if current_line:
                        lines.append(current_line)
                    current_line = char
            
            if current_line:
                lines.append(current_line)
            
            return lines
        
        # 创建临时图片用于测量文本
        temp_img = Image.new('RGB', (width, 100), color='white')
        temp_draw = ImageDraw.Draw(temp_img)
        
        # 计算实际需要的高度
        y_position = padding
        
        # 标题高度
        title_bbox = temp_draw.textbbox((0, 0), debate_data['topic'], font=title_font)
        title_height = title_bbox[3] - title_bbox[1] + 30
        y_position += title_height
        
        # 元信息高度
        meta_texts = [
            f"时间: {debate_data.get('timestamp', '')}",
            f"正方: {debate_data['pro_side']['model_info']}",
            f"反方: {debate_data['con_side']['model_info']}",
            f"轮次: {debate_data.get('max_rounds', 0)}轮"
        ]
        meta_line_height = 28
        y_position += len(meta_texts) * meta_line_height + 40
        
        # 计算内容高度
        for msg in debate_data['messages']:
            # 发言者标题
            y_position += 40
            
            # 内容文本
            lines = wrap_text(msg['content'], content_font, content_width, temp_draw)
            content_line_height = 26
            y_position += len(lines) * content_line_height + 30
        
        # 添加底部padding
        y_position += padding
        
        # 创建最终图片
        img = Image.new('RGB', (width, y_position), color='white')
        draw = ImageDraw.Draw(img)
        
        # 重置y位置
        y_position = padding
        
        # 绘制标题（居中）
        title_bbox = draw.textbbox((0, 0), debate_data['topic'], font=title_font)
        title_width = title_bbox[2] - title_bbox[0]
        title_x = (width - title_width) // 2
        draw.text((title_x, y_position), debate_data['topic'], 
                 fill='#1a1a1a', font=title_font)
        y_position += title_height
        
        # 绘制分隔线
        draw.line([(padding, y_position), (width - padding, y_position)], 
                 fill='#e0e0e0', width=2)
        y_position += 20
        
        # 绘制元信息
        for text in meta_texts:
            draw.text((padding, y_position), text, fill='#666666', font=meta_font)
            y_position += meta_line_height
        
        y_position += 40
        
        # 绘制辩论内容
        for msg in debate_data['messages']:
            speaker = "正方" if msg['speaker'] == 'pro' else "反方"
            icon = "🔵" if msg['speaker'] == 'pro' else "🔴"
            color = (41, 98, 255) if msg['speaker'] == 'pro' else (220, 38, 38)
            
            # 绘制发言者标题
            speaker_text = f"{icon} {speaker} - 第{msg['round']}轮"
            draw.text((padding, y_position), speaker_text, 
                     fill=color, font=header_font)
            y_position += 40
            
            # 绘制内容
            lines = wrap_text(msg['content'], content_font, content_width, draw)
            for line in lines:
                draw.text((padding, y_position), line, fill='#2a2a2a', font=content_font)
                y_position += 26
            
            y_position += 30
        
        # 保存为字节流
        buffer = io.BytesIO()
        img_format = 'JPEG' if format.upper() == 'JPG' else 'PNG'
        
        if img_format == 'JPEG':
            # JPEG不支持透明度，确保背景是白色
            img = img.convert('RGB')
        
        img.save(buffer, format=img_format, quality=95)
        
        img_bytes = buffer.getvalue()
        buffer.close()
        
        return img_bytes
