# status of one notebook of the second team account through the official API
import requests; from kapi import P
from kagglesdk import KaggleClient
from kagglesdk.kernels.types.kernels_api_service import ApiGetKernelSessionStatusRequest
def status(u,n):
    try:
        with KaggleClient(api_token=P) as c: r=ApiGetKernelSessionStatusRequest(); r.user_name=u; r.kernel_slug='vn-tone-'+n; return str(c.kernels.kernels_api_client.get_kernel_session_status(r).status).split('.')[-1]
    except requests.exceptions.HTTPError as e: return f'HTTP {e.response.status_code}'
