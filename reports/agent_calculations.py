from django.utils.timezone import now
from rest_framework.response import Response
from .models import ccmCampaigns ,CampaignField ,VirtualQueue ,AgentCallLog,LeadEvaluation,ManualCallsRecording
from django.http import JsonResponse
from django.views.decorators.http import require_http_methods
from rest_framework.views import APIView
from django.db.models import F ,Count,Sum, IntegerField, Case, When , TimeField , Func , ExpressionWrapper ,CharField ,Q,FloatField,Value
from collections import defaultdict
import time

class AgentCalculationsView(APIView):
    
    def get(self, request):
        start_of_day = now().replace(hour=0, minute=0, second=0, microsecond=0)
        today_data_agent_wise = {}

        agent_logs = AgentCallLog.objects.filter(
            answer_time__isnull=False,
            #time_id__gte=start_of_day.timestamp()
        ).values('agent').annotate(
            totalCalls=Count('id'),
            calls_within_sla=Sum(
                Case(
                    When(
                        answer_time__isnull=False,
                        time_id__isnull=False,
                        answer_time__gte=F('time_id'),
                        answer_time__lte=ExpressionWrapper(F('time_id') + Value(30), output_field=FloatField()),
                        then=Value(1)
                    ),
                    default=Value(0),
                    output_field=FloatField()
                )
            ),
            sla_percentage=ExpressionWrapper(
                Sum(
                    Case(
                        When(
                            answer_time__isnull=False,
                            time_id__isnull=False,
                            answer_time__gte=F('time_id'),
                            answer_time__lte=ExpressionWrapper(F('time_id') + Value(30), output_field=FloatField()),
                            then=Value(1)
                        ),
                        default=Value(0),
                        output_field=FloatField()
                    )
                ) * 100.0 / Count('id'),
                output_field=FloatField()
            ),
            totalTalkTime=Sum('duration', default=0),
            ASA=ExpressionWrapper(Sum('wait_sec', default=0) / Count('id'), output_field=FloatField()),
            AHT=ExpressionWrapper((Sum(F('duration'), default=0) + Sum(F('wrapup_sec'), default=0)) / Count('id'), output_field=FloatField()),
            AWT=ExpressionWrapper(Sum('wrapup_sec', default=0) / Count('id'), output_field=FloatField())
        )

        for log in agent_logs:
            agent = log['agent']
            today_data_agent_wise[agent] = {
                'totalCalls': log['totalCalls'],
                'calls_within_sla': log['calls_within_sla'],
                'sla_percentage': log['sla_percentage'],
                'totalTalkTime': log['totalTalkTime'],
                'ASA': log['ASA'],
                'AHT': log['AHT'],
                'AWT': log['AWT'],
            }

        return JsonResponse(today_data_agent_wise)
