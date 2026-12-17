"""Eucampia 판 위치 — 말단판 · 중간판 · 모름 (P35 4절).

**칸을 더하기만 한다.** `db_default` 가 있어 이 칸을 모르는 옛 파이프라인 이미지의
INSERT 도 받는다 — **파이프라인 이미지는 안 굽는다.** 옛 행은 전부 빈 값("안 봤다")
이다. 되돌리면 칸을 걷고, **사람이 매긴 값이 사라진다** — 재생성 불가라 되돌리기
전에 사본을 뜬다.
"""

from django.db import migrations, models


class Migration(migrations.Migration):

    dependencies = [
        ('viewer', '0058_slide_microcount'),
    ]

    operations = [
        migrations.AddField(
            model_name='diatomobject',
            name='valve_pos',
            field=models.CharField(
                blank=True, choices=[('terminal', '말단판'),
                                     ('intercalary', '중간판'),
                                     ('unsure', '모름')],
                db_default='', default='', max_length=12),
        ),
    ]
