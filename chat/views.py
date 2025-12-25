from django.shortcuts import render
from django.http import JsonResponse

import google.generativeai as genai # Thư viện của Gemini
import os
from dotenv import load_dotenv
load_dotenv()

# Load biến môi trường nếu dùng .env

GOOGLE_API_KEY = "AIzaSyDrqEBCF1KL5nrvbRX5OaVm7G7T5JWBteY"
# Thiết lập API key
#genai.configure(api_key=os.getenv("GOOGLE_API_KEY"))  # Hoặc gán trực tiếp tại đây
genai.configure(api_key=GOOGLE_API_KEY)
model_name = 'gemini-2.0-flash'
generative_model = genai.GenerativeModel(model_name)
# Tạo model Gemini
#model = genai.GenerativeModel('gemini-pro')

def index(request):
    return render(request, 'chat/index.html')

def get_response(request):
    user_message = request.GET.get('message')
    try:
        #response = model_name.generate_content(user_message)
        response = generative_model.generate_content(user_message)
        content = response.text
    except Exception as e:
        content = f"Đã xảy ra lỗi: {str(e)}"
    return JsonResponse({'response': content})