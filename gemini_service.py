import google.generativeai as genai
import requests
from config import Config

class GeminiService:
    def __init__(self):
        """Khởi tạo Gemini service với API key"""
        genai.configure(api_key=Config.GEMINI_API_KEY)
        self.model = genai.GenerativeModel('gemini-pro')
    
    def generate_response(self, message, conversation_history=None):
        """
        Sinh câu trả lời từ Gemini API
        
        Args:
            message (str): Câu hỏi từ user
            conversation_history (list): Lịch sử hội thoại trước đó (optional)
        
        Returns:
            str: Câu trả lời từ AI
        """
        try:
            # Tạo context từ lịch sử hội thoại nếu có
            context = ""
            if conversation_history:
                context = "Đây là lịch sử hội thoại trước đó:\n"
                for msg in conversation_history[-10:]:  # Chỉ lấy 10 tin nhắn gần nhất
                    role = "User" if msg.get('is_user') else "Assistant"
                    context += f"{role}: {msg.get('content')}\n"
                context += "\nHãy trả lời câu hỏi mới dựa trên ngữ cảnh trên:\n"
            
            # Tạo prompt hoàn chỉnh
            full_prompt = f"{context}{message}"
            
            # Gọi Gemini API
            response = self.model.generate_content(full_prompt)
            
            if response.text:
                return response.text
            else:
                return "Xin lỗi, tôi không thể tạo câu trả lời cho câu hỏi này."
        
        except Exception as e:
            print(f"Error calling Gemini API: {str(e)}")
            return f"Xin lỗi, có lỗi xảy ra khi xử lý yêu cầu: {str(e)}"
    
    def generate_conversation_title(self, first_message):
        """
        Tạo title cho cuộc hội thoại dựa trên tin nhắn đầu tiên
        
        Args:
            first_message (str): Tin nhắn đầu tiên của user
        
        Returns:
            str: Title cho cuộc hội thoại
        """
        try:
            prompt = f"Hãy tạo một tiêu đề ngắn gọn (tối đa 50 ký tự) cho cuộc hội thoại dựa trên câu hỏi này: '{first_message}'"
            response = self.model.generate_content(prompt)
            
            if response.text:
                title = response.text.strip().replace('"', '').replace("'", "")
                return title[:50] if len(title) > 50 else title
            else:
                return "Hội thoại mới"
        
        except Exception as e:
            print(f"Error generating title: {str(e)}")
            return "Hội thoại mới"
