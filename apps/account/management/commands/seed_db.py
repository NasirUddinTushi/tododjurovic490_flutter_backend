from django.core.management.base import BaseCommand
from django.core.files.base import ContentFile
from django.utils import timezone
from datetime import timedelta
import random
from apps.account.models import User, PasswordResetOTP
from apps.blog.models import Blog
from apps.chat.models import GroupMessage, Poll, PollOption, Vote
from apps.notifications.models import Device, Notification
from apps.profiles.models import PrivacyPolicy, TermsAndConditions, FAQ
from apps.trips.models import (
    TripPlan, TripInterest, Location, TripPreference, TripInvitation,
    PopularDestination, TripLocation, SlideImage
)


class Command(BaseCommand):
    help = 'Seed the database with sample data'

    def handle(self, *args, **options):
        self.stdout.write('Starting database seeding...')

        # Create users
        users_data = [
            {'email': 'user1@example.com', 'first_name': 'John', 'last_name': 'Doe', 'phone': '1234567890', 'location': 'New York, NY'},
            {'email': 'user2@example.com', 'first_name': 'Jane', 'last_name': 'Smith', 'phone': '0987654321', 'location': 'Los Angeles, CA'},
            {'email': 'user3@example.com', 'first_name': 'Bob', 'last_name': 'Johnson', 'phone': '1122334455', 'location': 'Chicago, IL'},
            {'email': 'user4@example.com', 'first_name': 'Alice', 'last_name': 'Williams', 'phone': '5566778899', 'location': 'Houston, TX'},
            {'email': 'user5@example.com', 'first_name': 'Charlie', 'last_name': 'Brown', 'phone': '9988776655', 'location': 'Phoenix, AZ'},
        ]
        users = []
        for data in users_data:
            user, created = User.objects.get_or_create(
                email=data['email'],
                defaults={
                    'first_name': data['first_name'],
                    'last_name': data['last_name'],
                    'phone': data['phone'],
                    'location': data['location'],
                    'is_active': True,
                }
            )
            if created:
                user.set_password('password123')
                user.save()
            users.append(user)

        self.stdout.write(f'Created {len(users)} users')

        # Create trip interests
        interests_data = ['National Parks', 'City Exploration', 'American Cuisine', 'Hiking', 'Beach Relaxation', 'Shopping Malls', 'Sports Events', 'Nightlife']
        interests = []
        for name in interests_data:
            interest, created = TripInterest.objects.get_or_create(name=name, defaults={'is_active': True})
            interests.append(interest)

        self.stdout.write(f'Created {len(interests)} trip interests')

        # Create locations
        locations_data = [
            {'city_name': 'New York', 'description': 'The Big Apple, financial capital'},
            {'city_name': 'Los Angeles', 'description': 'Entertainment capital of the world'},
            {'city_name': 'Chicago', 'description': 'Windy City with great architecture'},
            {'city_name': 'Miami', 'description': 'Sunny beaches and vibrant culture'},
            {'city_name': 'San Francisco', 'description': 'Tech hub with iconic landmarks'},
        ]
        locations = []
        for data in locations_data:
            location, created = Location.objects.get_or_create(
                city_name=data['city_name'],
                defaults={
                    'description': data['description'],
                    'image': ContentFile(b'dummy image data', name=f'{data["city_name"].lower()}.jpg')
                }
            )
            locations.append(location)

        self.stdout.write(f'Created {len(locations)} locations')

        # Create trip plans
        trip_plans = []
        for i, user in enumerate(users[:3]):  # First 3 users create trips
            trip_plan, created = TripPlan.objects.get_or_create(
                user=user,
                trip_name=f'Trip {i+1} by {user.first_name}',
                defaults={'image': None}
            )
            trip_plans.append(trip_plan)

        self.stdout.write(f'Created {len(trip_plans)} trip plans')

        # Create trip preferences
        for user in users:
            for trip_plan in trip_plans:
                pref, created = TripPreference.objects.get_or_create(
                    user=user,
                    trip_plan=trip_plan,
                    defaults={
                        'travel_distance': random.randint(100, 1000),
                        'trip_duration': random.randint(1, 14),
                        'budget': random.randint(500, 5000),
                        'available_dates': {'start': '2024-01-01', 'end': '2024-12-31'},
                    }
                )
                if created:
                    pref.preferred_locations.set(random.sample(locations, random.randint(1, 3)))
                    pref.interests.set(random.sample(interests, random.randint(1, 3)))

        self.stdout.write('Created trip preferences')

        # Create trip invitations
        for trip_plan in trip_plans:
            for user in users[1:]:  # Invite other users
                if user != trip_plan.user:
                    invitation, created = TripInvitation.objects.get_or_create(
                        trip_plan=trip_plan,
                        inviter=trip_plan.user,
                        invitee=user,
                        defaults={'status': random.choice(['pending', 'accepted', 'declined'])}
                    )

        self.stdout.write('Created trip invitations')

        # Create popular destinations
        usa_destinations = {
            'New York': ['Times Square', 'Central Park', 'Statue of Liberty'],
            'Los Angeles': ['Hollywood', 'Santa Monica Pier', 'Griffith Observatory'],
            'Chicago': ['Millennium Park', 'Navy Pier', 'Art Institute'],
            'Miami': ['South Beach', 'Everglades', 'Wynwood Walls'],
            'San Francisco': ['Golden Gate Bridge', 'Alcatraz', 'Fisherman\'s Wharf'],
        }
        for location in locations:
            dest_names = usa_destinations.get(location.city_name, [f'Popular spot in {location.city_name}'])
            for name in dest_names:
                dest, created = PopularDestination.objects.get_or_create(
                    location=location,
                    name=name,
                    defaults={'image': ContentFile(b'dummy image data', name=f'popular_{name.lower().replace(" ", "_")}.jpg')}
                )
                if created:
                    dest.highlight.set(random.sample(interests, random.randint(1, 2)))

        self.stdout.write('Created popular destinations')

        # Create trip locations
        for trip_plan in trip_plans:
            for location in random.sample(locations, random.randint(1, 3)):
                trip_loc, created = TripLocation.objects.get_or_create(
                    trip_plan=trip_plan,
                    location=location,
                    defaults={'like_count': random.randint(0, 10)}
                )

        self.stdout.write('Created trip locations')

        # Create slide images
        for i in range(3):
            slide, created = SlideImage.objects.get_or_create(
                slide_image=ContentFile(b'dummy slide data', name=f'slide_{i+1}.jpg'),
                defaults={'is_show': True}
            )

        self.stdout.write('Created slide images')

        # Create blogs
        usa_blog_titles = [
            'Exploring the Grand Canyon: A Hiker\'s Paradise',
            'Best BBQ Joints in Texas',
            'Hidden Gems of New York City',
            'California Wine Country Adventures',
            'Florida Keys Road Trip Guide',
            'Chicago Deep Dish Pizza Tour',
            'Hiking in the Rockies',
            'Las Vegas Entertainment Guide',
            'New Orleans Jazz Festival Experience',
            'Seattle Coffee Culture'
        ]
        for user in users:
            for i in range(2):
                title = random.choice(usa_blog_titles)
                blog, created = Blog.objects.get_or_create(
                    user=user,
                    title=title,
                    defaults={
                        'content': f'Discover the wonders of {title.split(":")[0]} in this detailed guide. From stunning landscapes to local culture, this destination has something for everyone.',
                        'image': None
                    }
                )

        self.stdout.write('Created blogs')

        # Create group messages
        for trip_plan in trip_plans:
            for user in trip_plan.members.all()[:2]:  # First 2 members
                message, created = GroupMessage.objects.get_or_create(
                    group=trip_plan,
                    user=user,
                    text=f'Hello from {user.first_name}!',
                    defaults={'timestamp': timezone.now()}
                )

        self.stdout.write('Created group messages')

        # Create polls
        for trip_plan in trip_plans:
            poll, created = Poll.objects.get_or_create(
                group=trip_plan,
                question=f'Poll for {trip_plan.trip_name}',
                created_by=trip_plan.user,
                defaults={'created_at': timezone.now()}
            )
            if created:
                # Create options
                options = []
                for opt_text in ['Option 1', 'Option 2', 'Option 3']:
                    option, _ = PollOption.objects.get_or_create(poll=poll, text=opt_text)
                    options.append(option)
                # Create votes
                for user in trip_plan.members.all():
                    vote, _ = Vote.objects.get_or_create(
                        option=random.choice(options),
                        user=user,
                        defaults={'created_at': timezone.now()}
                    )

        self.stdout.write('Created polls, options, and votes')

        # Create devices
        for user in users:
            device, created = Device.objects.get_or_create(
                user=user,
                token=f'token_{user.id}',
                defaults={'last_seen': timezone.now()}
            )

        self.stdout.write('Created devices')

        # Create notifications
        for user in users:
            notification, created = Notification.objects.get_or_create(
                user=user,
                title='Welcome!',
                body='Welcome to the app!',
                defaults={'created_at': timezone.now()}
            )

        self.stdout.write('Created notifications')

        # Create password reset OTPs
        for user in users[:2]:  # For first 2 users
            otp, created = PasswordResetOTP.objects.get_or_create(
                user=user,
                code='123456',
                defaults={
                    'expires_at': timezone.now() + timedelta(hours=1),
                    'is_used': False,
                    'is_verified': False
                }
            )

        self.stdout.write('Created password reset OTPs')

        # Create profiles data
        privacy, created = PrivacyPolicy.objects.get_or_create(
            content='This Privacy Policy describes how TripPlanner ("we," "us," or "our") collects, uses, and protects your personal information when you use our mobile application. We are committed to protecting your privacy in accordance with applicable U.S. laws including the California Consumer Privacy Act (CCPA).',
            defaults={'file': None}
        )

        terms, created = TermsAndConditions.objects.get_or_create(
            content='These Terms and Conditions govern your use of the TripPlanner mobile application. By accessing or using our service, you agree to be bound by these terms. Our service is operated in the United States and subject to U.S. federal and state laws.',
            defaults={'file': None}
        )

        faqs = [
            {'question': 'What is TripPlanner?', 'answer': 'TripPlanner is a mobile app designed to help users plan and organize trips across the United States, connect with fellow travelers, and discover amazing destinations.'},
            {'question': 'Is the app free to use?', 'answer': 'Yes, basic features are free. Premium features may require a subscription.'},
            {'question': 'How do I create a trip plan?', 'answer': 'Simply sign up, select your destination, add members, and start planning activities, accommodations, and itineraries.'},
            {'question': 'Can I invite friends to join my trip?', 'answer': 'Absolutely! You can invite friends via email or share a unique trip code.'},
            {'question': 'What destinations are covered?', 'answer': 'We focus on popular U.S. destinations including major cities, national parks, and tourist attractions across all 50 states.'},
        ]
        for faq_data in faqs:
            faq, created = FAQ.objects.get_or_create(
                question=faq_data['question'],
                defaults={'answer': faq_data['answer']}
            )

        self.stdout.write('Created privacy policy, terms, and FAQ')

        self.stdout.write(self.style.SUCCESS('Database seeding completed successfully!'))