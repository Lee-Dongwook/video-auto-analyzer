
from abc import ABC, abstractmethod

from app.domains.discovery.schemas import (
    DiscoveryPlatform,
    DiscoveryProviderResponse,
    DiscoverySearchRequest,
)

class DiscoveryProvider(ABC):
    platform: DiscoveryPlatform

    @abstractmethod
    async def search(
        self,
        request: DiscoverySearchRequest,
    ) -> DiscoveryProviderResponse:
        """
        Search videos from the provider.

        Implementations must normalize platform-specific
        responses into DiscoveryProviderResponse.
        """
        raise NotImplementedError
