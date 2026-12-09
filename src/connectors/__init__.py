import os
from .mock import MockProvider

def get_provider():
    mode = os.getenv("PROVIDER_MODE", "mock").lower()
    if mode == "entra":
        from .entra import EntraProvider
        return EntraProvider()
    if mode == "okta":
        from .okta import OktaProvider
        return OktaProvider()
    return MockProvider()
