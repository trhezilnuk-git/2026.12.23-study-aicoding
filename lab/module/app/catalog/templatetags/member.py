"""상품 목록 표의 회원가 칸에 쓰는 템플릿 필터.

    {% load member %}
    {{ product.price|member_price:member_tier|won }}
"""

from django import template
from django.conf import settings

register = template.Library()


def discount_rate(tier):
    """회원 등급의 할인율(%). 설정을 읽는 곳은 여기 하나다."""
    return settings.MEMBER_DISCOUNT_RATES[tier]


@register.filter
def member_price(price, tier):
    """정가와 회원 등급으로 회원가(원)를 계산한다. 모든 화면이 이 함수를 쓴다."""
    discounted = price * (100 - discount_rate(tier)) // 100
    return discounted - discounted % 10  # 10원 미만 버림
