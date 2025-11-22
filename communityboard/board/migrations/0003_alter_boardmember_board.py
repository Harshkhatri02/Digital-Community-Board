# Migration to fix BoardMember board_id NOT NULL constraint

from django.db import migrations, models
import django.db.models.deletion


class Migration(migrations.Migration):

    dependencies = [
        ('board', '0002_add_restrictions'),
    ]

    operations = [
        # Alter the board field to allow NULL
        migrations.AlterField(
            model_name='boardmember',
            name='board',
            field=models.ForeignKey(blank=True, null=True, on_delete=django.db.models.deletion.CASCADE, to='board.board'),
        ),
    ]
