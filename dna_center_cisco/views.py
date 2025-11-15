import token
from django.shortcuts import render
from dna_center_cisco.dnac_network import DNAC_Manager
from .models import NumberSet
from django.http import HttpResponse

# Create your views here.
def home(request):
    if(request.method == 'POST'):
        manager = DNAC_Manager()
        ipDevice = request.POST.get("ipDevice")
        auth_success = manager.get_auth_token(display_token=False)
        devices = []
        simplified = []

        if auth_success:
            token = manager.get_auth_token(display_token=True)
            devices = manager.get_network_devices()

            for device in devices:
                simplified.append({
                    'hostname': device.get('hostname'),
                    'ip': device.get('managementIpAddress'),
                    'platform': device.get('platformId'),
                    'status': device.get('reachabilityStatus')
                })

            interface = manager.get_device_interfaces(ipDevice)
            simplifiedInterface = []

            if interface is not None:
                for interface in interface:
                    simplifiedInterface.append({
                        'portName': interface.get('portName'),
                        'status': interface.get('status'),
                        'vlanId': interface.get('vlanId'),
                        'speed': interface.get('speed')
                    })                
        context = {
            'auth_success': token,
            'devices': simplified,
            'interfaces': simplifiedInterface,
            'ipDevice': ipDevice
        }

        NumberSet.objects.create(
            auth_success=token,
            devices=simplified,
            interfaces=simplifiedInterface,
        )

        return render(request, 'dnc_center_result.html',  context)   

    return render(request, 'dnc_center_result.html')

def list_sets(request):
    sets = NumberSet.objects.all().order_by('-created_at')
    output = "<h2>Row:</h2><br>"
    for s in sets:
        output += f"""
        <strong>{s.created_at.strftime('%Y-%m-%d %H:%M:%S')}</strong><br>
        Token: {s.auth_success}<br>
        Devices: {s.devices}<br>
        Interfaces: {s.interfaces}<br>
        """
    return HttpResponse(output)
