# Generated migration for adding Community model and restrictions

from django.conf import settings
from django.db import migrations, models
import django.db.models.deletion


class Migration(migrations.Migration):

    dependencies = [
        migrations.swappable_dependency(settings.AUTH_USER_MODEL),
        ('board', '0001_initial'),
    ]

    operations = [
        # Create Community model
        migrations.CreateModel(
            name='Community',
            fields=[
                ('id', models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name='ID')),
                ('name', models.CharField(max_length=100, unique=True)),
                ('description', models.TextField(blank=True)),
                ('created_at', models.DateTimeField(auto_now_add=True)),
                ('admin', models.ForeignKey(on_delete=django.db.models.deletion.CASCADE, related_name='communities_admin', to=settings.AUTH_USER_MODEL)),
            ],
            options={
                'verbose_name_plural': 'Communities',
            },
        ),
        # Add community field to Board
        migrations.AddField(
            model_name='board',
            name='community',
            field=models.ForeignKey(blank=True, null=True, on_delete=django.db.models.deletion.CASCADE, related_name='boards', to='board.community'),
        ),
        # Add community field to BoardMember and change unique_together
        migrations.AddField(
            model_name='boardmember',
            name='community',
            field=models.ForeignKey(blank=True, null=True, on_delete=django.db.models.deletion.CASCADE, to='board.community'),
        ),
        # Remove old unique_together and add new one
        migrations.AlterUniqueTogether(
            name='boardmember',
            unique_together=set(),
        ),
        migrations.AlterUniqueTogether(
            name='boardmember',
            unique_together={('user', 'community')},
        ),
        # Add restriction field
        migrations.AddField(
            model_name='boardmember',
            name='restriction',
            field=models.CharField(
                choices=[('read_only', 'Read Only'), ('comment_only', 'View & Comment'), ('full_access', 'Full Access (Like & Comment)')],
                default='full_access',
                max_length=20
            ),
        ),
    ]
