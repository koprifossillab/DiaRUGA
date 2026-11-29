"""관찰마다 현미경 계수 — 센 시야 수 · 완형 각 수 · 메모 (P37).

**칸을 더하기만 한다.** `db_default` 가 있어 이 칸을 모르는 옛 파이프라인 이미지의
INSERT 도 받는다 — **파이프라인 이미지는 안 굽는다.** 옛 행은 시야 300 · 각 수
비어 있음(안 셌다)이 된다. 되돌리면 칸을 걷는다(적은 수가 사라진다).
"""

from django.db import migrations, models


class Migration(migrations.Migration):

    dependencies = [
        ('viewer', '0057_locality_resolution'),
    ]

    operations = [
        migrations.AddField(
            model_name='slide',
            name='mc_fields',
            field=models.PositiveSmallIntegerField(db_default=300, default=300),
        ),
        migrations.AddField(
            model_name='slide',
            name='mc_valves',
            field=models.PositiveIntegerField(blank=True, null=True),
        ),
        migrations.AddField(
            model_name='slide',
            name='mc_note',
            field=models.TextField(blank=True, db_default='', default=''),
        ),
    ]
