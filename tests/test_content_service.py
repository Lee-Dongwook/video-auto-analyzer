import pytest
from app.domains.content.schemas import TitleGenerationRequest
from app.domains.content.service import ContentService


@pytest.mark.integration
def test_generate_titles():
    service = ContentService()

    request = TitleGenerationRequest(
        video_description=(
            "A cute orange cat is sleeping peacefully "
            "on a sunny windowsill."
        ),
        tone="cute and engaging",
        count=5,
    )

    response = service.generate_titles(request)

    print("\n========== Generated Titles ==========")

    for index, title in enumerate(response.titles, start=1):
        print(f"{index}. {title}")

    print("======================================\n")

    assert len(response.titles) > 0
    assert len(response.titles) <= 5
    assert all(isinstance(title, str) for title in response.titles)
    assert all(title.strip() for title in response.titles)
