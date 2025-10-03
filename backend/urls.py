from django.contrib import admin
from django.urls import path
from gestion.views import RegisterView,BusLocationView, LoginView, MonitoreoDataView,EventosRecientesView,FlotaStatusView, AlertasActivasView, DespachoDataView,HistorialDecisionesView, IniciarSimulacionView # <-- CAMBIA LA IMPORTACIÓN

urlpatterns = [
    path('admin/', admin.site.urls),
    path('api/auth/register/', RegisterView.as_view(), name='register'),
    path('api/auth/login/', LoginView.as_view(), name='login'),
    path('api/monitoreo/', MonitoreoDataView.as_view(), name='monitoreo-data'),
    path('api/eventos/', EventosRecientesView.as_view(), name='eventos-recientes'),
    path('api/flota/', FlotaStatusView.as_view(), name='flota-status'),
    path('api/alertas/', AlertasActivasView.as_view(), name='alertas-activas'),
    path('api/despacho-data/', DespachoDataView.as_view(), name='despacho-data'),
    path('api/historial-decisiones/', HistorialDecisionesView.as_view(), name='historial-decisiones'),
    path('api/simulacion/iniciar/', IniciarSimulacionView.as_view(), name='iniciar-simulacion'),
    path('api/bus-locations/', BusLocationView.as_view(), name='bus-locations'), 
]
