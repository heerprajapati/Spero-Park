import io
from datetime import timedelta
from PIL import Image, ImageDraw
from django.contrib.auth.models import User
from django.core.files.base import ContentFile
from django.core.management.base import BaseCommand
from django.utils import timezone
from accounts.models import Profile
from park.models import Activity, Attraction, Event, Facility, GalleryImage, ParkInfo
from visitors.models import Enquiry


def _make_image(label, color=(27, 94, 52)):
    """Generate a clean placeholder PNG image in memory."""
    img = Image.new('RGB', (640, 400), color=color)
    draw = ImageDraw.Draw(img)
    draw.rectangle([20, 20, 620, 380], outline=(244, 180, 0), width=4)
    draw.text((45, 185), label[:35], fill=(255, 255, 255))
    buf = io.BytesIO()
    img.save(buf, format='PNG')
    filename = f'{label.lower().replace(" ", "_")}.png'
    return ContentFile(buf.getvalue(), name=filename)


class Command(BaseCommand):
    help = 'Seed sample data: 1 admin, 1 visitor, 5 activities, 5 attractions, 3 facilities, gallery & images.'

    def handle(self, *args, **options):
        ParkInfo.get_solo()

        if not User.objects.filter(username='admin').exists():
            User.objects.create_superuser('admin', 'admin@speropark.example.com', 'admin123')

        visitor, created = User.objects.get_or_create(
            username='visitor1',
            defaults={'first_name': 'Rahul Sharma', 'email': 'visitor1@example.com'},
        )
        if created:
            visitor.set_password('pass123')
            visitor.save()
            Profile.objects.get_or_create(user=visitor, defaults={'phone': '9876543210'})

        for i in range(1, 4):
            fac, _ = Facility.objects.get_or_create(
                name=f'Park Facility {i}',
                defaults={'description': f'Clean and accessible park facility #{i}.'},
            )
            if not fac.image:
                fac.image.save(f'facility_{i}.png', _make_image(fac.name, (34, 102, 68)), save=True)

        for i in range(1, 6):
            att, _ = Attraction.objects.get_or_create(
                name=f'Spero Attraction {i}',
                defaults={'description': f'Scenic attraction #{i} inside Spero Park.', 'location_note': f'Zone {i}'},
            )
            if not att.image:
                att.image.save(f'attraction_{i}.png', _make_image(att.name, (27, 94, 52)), save=True)

        for i, (name, price) in enumerate(
            [
                ('Paddle Boating', 'Rs. 100'),
                ('Nature Cycling', 'Rs. 80'),
                ('Morning Bird Walk', 'Free'),
                ('Botanical Tour', 'Rs. 50'),
                ('Yoga Lawn', 'Free'),
            ],
            start=1,
        ):
            act, _ = Activity.objects.get_or_create(
                name=name,
                defaults={
                    'description': f'Safe and guided {name.lower()} experience.',
                    'timing': '7:00 AM - 6:00 PM',
                    'price': price,
                    'age_limit': 'All ages' if i % 2 else '8+ years',
                },
            )
            if not act.image:
                act.image.save(f'activity_{i}.png', _make_image(act.name, (46, 139, 87)), save=True)

        if not GalleryImage.objects.exists():
            for i in range(1, 5):
                gi = GalleryImage(title=f'Spero Park View {i}')
                gi.image.save(f'gallery_{i}.png', _make_image(f'Spero Park View {i}', (15, 56, 31)), save=True)

        Event.objects.get_or_create(
            title='Weekend Nature Walk',
            defaults={'description': 'Join our Sunday morning guided nature walk.', 'date': timezone.localdate() + timedelta(days=5)},
        )

        if not Enquiry.objects.exists():
            Enquiry.objects.create(
                name='Anita',
                email='anita@example.com',
                phone='9999999999',
                subject='Group Visit',
                message='Can we book for 20 students?',
            )

        self.stdout.write(self.style.SUCCESS('Sample data and images seeded successfully.'))
