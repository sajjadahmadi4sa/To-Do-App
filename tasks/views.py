from django.views.generic import ListView, CreateView, UpdateView, DeleteView
from django.shortcuts import redirect
from django.contrib.auth.mixins import LoginRequiredMixin

from .models import Task
from .forms import TaskForm
import os
import requests

from django.core.cache import cache
from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status


class CreateTaskView(LoginRequiredMixin, CreateView):
    template_name = 'index.html'
    form_class = TaskForm
    success_url = '/task_list/'

    def form_valid(self, form):
        form.instance.author = self.request.user
        return super().form_valid(form)


class ListTaskView(LoginRequiredMixin, ListView):
    model = Task
    template_name = 'task_list.html'
    context_object_name = 'tasks'

    def get_queryset(self):
        return Task.objects.filter(author=self.request.user)


class DoneTaskView(LoginRequiredMixin, UpdateView):
    model = Task
    fields = ['status']
    success_url = '/task_list/'

    def get_queryset(self):
        return Task.objects.filter(author=self.request.user)

    def post(self, request, *args, **kwargs):
        task = self.get_object()
        task.status = not task.status
        task.save()
        return redirect(self.success_url)


class DeleteTaskView(LoginRequiredMixin, DeleteView):
    model = Task
    success_url = '/task_list/'

    def get_queryset(self):
        return Task.objects.filter(author=self.request.user)
    
    
class EditTaskView(LoginRequiredMixin, UpdateView):
    model = Task
    form_class = TaskForm
    template_name = 'edit_task.html'
    success_url = '/task_list/'

    def get_queryset(self):
        return Task.objects.filter(author=self.request.user)





class WeatherAPIView(APIView):

    def get(self, request):
        
        city = os.getenv("WEATHER_CITY", "Tehran")
        cache_key = f"weather_{city.lower()}"
        weather_data = cache.get(cache_key)
        if weather_data is None:
            api_key = os.getenv("OPENWEATHER_API_KEY")
            api_key = os.getenv("OPENWEATHER_API_KEY")
            if not api_key:
                return Response(
                    {"error": "OpenWeather API Key تنظیم نشده است."},
                    status=status.HTTP_500_INTERNAL_SERVER_ERROR,)

            try:
                response = requests.get(
                    "https://api.openweathermap.org/data/2.5/weather",
                    params={
                        "q": city,
                        "appid": api_key,
                        "units": "metric",
                        "lang": "fa",},timeout=10,)
                response.raise_for_status()
                data = response.json()
                weather_data = {
                    "city": data["name"],
                    "temperature": data["main"]["temp"],
                    "feels_like": data["main"]["feels_like"],
                    "description": data["weather"][0]["description"],
                    "humidity": data["main"]["humidity"],
                    "wind_speed": data["wind"]["speed"],}
                cache.set(cache_key, weather_data, 1200)

            except requests.RequestException:
                return Response(
                    {"error": "دریافت اطلاعات آب‌وهوا ناموفق بود."},
                    status=status.HTTP_503_SERVICE_UNAVAILABLE,)
                
        return Response(weather_data)