from rest_framework.response import Response
from .models import ccmCampaigns ,CampaignField  ,VirtualQueue ,ManualCallsRecording,AgentLogins , QueueLog,AgentBreak
from django.http import JsonResponse
from rest_framework.views import APIView
from datetime import datetime 
import requests
import json

#http://127.0.0.1:8000/api/campaign_summary_report_api/?start_date=2024-11-11&end_date=2024-12-14&format=json&clients=infoarc&queue=infoarc&groupOndate=1&groupBy=campaign

class CampaignSummaryReportAPIView(APIView):
    def get(self, request):
        
        # groupOndate = get_int_from_request(request, 'groupOndate')
        # groupBy = request.GET.get('groupBy') 
        API_URL = "http://localhost/telephony-api/api/v1/campaign_summary"
        # API_URL = "https://testbed-voice.enteract.cloud/api/v1/campaign_summary"
        groupOndate = 1
        groupBy = 'campaign' 

        start_date = request.GET.get('start_date') + ' 00:00:00'
        end_date = request.GET.get('end_date') + ' 23:59:59'
        start_date = datetime.strptime(start_date, "%Y-%m-%d %H:%M:%S") if start_date else None
        end_date = datetime.strptime(end_date, "%Y-%m-%d %H:%M:%S") if end_date else None

        # Check if both dates are provided
        if not start_date or not end_date:
            return JsonResponse({"error": "Both start_date and end_date must be provided."}, status=400)

        # Ensure start_date is less than end_date
        if start_date >= end_date:
            return JsonResponse({"error": "start_date must be earlier than end_date."}, status=400)

        # Ensure the range is within 100 days
        if (end_date - start_date).days > 100:
            return JsonResponse({"error": "The date range cannot exceed 100 days."}, status=400)
 
        queue =request.GET.getlist('queue')
        
        if start_date and end_date:
            start_timestamp = int(datetime.strptime(request.GET.get('start_date')+ ' 00:00:00', '%Y-%m-%d %H:%M:%S').timestamp())
            end_timestamp = int(datetime.strptime(request.GET.get('end_date')+ ' 23:59:59', '%Y-%m-%d %H:%M:%S').timestamp())
            
            params = {
                "start_date": request.GET.get('start_date'),
                "end_date": request.GET.get('end_date'),
                "clients": request.GET.get('clients'),
                "queue": json.dumps(queue),
                "group_on_date": 1,
                "group_by": "campaign"
            }
            headers = {
                "Content-Type": "application/json",
            }
            print(params)
            try:
                response = requests.get(API_URL, headers=headers, params=params)
                response.raise_for_status()
                data = response.json()
                # Check if the response contains success = true
                if data.get("success"):
                    response = {
                        'message':"Campaign Summary Report",
                        'data': data.get("data", []) ,
                    }
                    return JsonResponse(response, safe=False)
                else:
                    return JsonResponse({"error": data.get("message", "Unknown error")}, status=400)
            except requests.exceptions.RequestException as e:
                return JsonResponse({"error": str(e)}, status=500)
            
        else:
            return Response({"error": "Start and end dates are required"}, status=400)
 

def get_int_from_request(request, param_name, default=0):
    param_str = request.GET.get(param_name)
    return int(param_str) if param_str and param_str.isdigit() else default
