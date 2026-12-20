
# estate/serializers.py

from django.contrib.auth.models import User
from django.db import transaction
from django.core.exceptions import ValidationError as DjangoValidationError

from rest_framework import serializers

from .models import (
    Country,
    State,
    Region,
    City,
    LocalGovernment,
    AgentProfile,
    VisitorProfile,
    Property,
    PropertyImage,
)


# =====================================================
# USER SERIALIZER
# =====================================================

class UserSerializer(serializers.ModelSerializer):

    class Meta:
        model = User
        fields = [
            "id",
            "username",
            "email",
            "first_name",
            "last_name",
        ]
        read_only_fields = ["id"]


# =====================================================
# GEOGRAPHICAL SERIALIZERS
# =====================================================

class CountrySerializer(serializers.ModelSerializer):

    class Meta:
        model = Country
        fields = ["id", "name", "code"]


class StateSerializer(serializers.ModelSerializer):

    country_name = serializers.CharField(
        source="country.name",
        read_only=True
    )

    class Meta:
        model = State
        fields = [
            "id",
            "name",
            "country",
            "country_name",
        ]


class RegionSerializer(serializers.ModelSerializer):

    state_name = serializers.CharField(
        source="state.name",
        read_only=True
    )

    class Meta:
        model = Region
        fields = [
            "id",
            "name",
            "state",
            "state_name",
        ]


class CitySerializer(serializers.ModelSerializer):

    state_name = serializers.CharField(
        source="state.name",
        read_only=True
    )

    region_name = serializers.CharField(
        source="region.name",
        read_only=True,
        allow_null=True
    )

    class Meta:
        model = City
        fields = [
            "id",
            "name",
            "state",
            "state_name",
            "region",
            "region_name",
        ]


class LocalGovernmentSerializer(serializers.ModelSerializer):

    city_name = serializers.CharField(
        source="city.name",
        read_only=True
    )

    class Meta:
        model = LocalGovernment
        fields = [
            "id",
            "name",
            "city",
            "city_name",
        ]


# =====================================================
# AGENT PROFILE SERIALIZER
# =====================================================

class AgentProfileSerializer(serializers.ModelSerializer):

    user = UserSerializer(read_only=True)

    class Meta:
        model = AgentProfile
        fields = [
            "id",
            "user",
            "full_name",
            "phone_number",
            "address",
            "profile_picture",
            "is_verified",
            "created_at",
        ]

        read_only_fields = [
            "id",
            "user",
            "is_verified",
            "created_at",
        ]


# =====================================================
# AGENT REGISTRATION SERIALIZER
# =====================================================

class AgentRegistrationSerializer(serializers.ModelSerializer):

    username = serializers.CharField(write_only=True)
    email = serializers.EmailField(write_only=True)
    password = serializers.CharField(
        write_only=True,
        min_length=8,
        style={"input_type": "password"}
    )

    full_name = serializers.CharField(max_length=150)
    phone_number = serializers.CharField(max_length=25)
    address = serializers.CharField()

    class Meta:
        model = AgentProfile
        fields = [
            "username",
            "email",
            "password",
            "full_name",
            "phone_number",
            "address",
            "profile_picture",
        ]

    def validate_username(self, value):
        if User.objects.filter(username=value).exists():
            raise serializers.ValidationError(
                "This username is already registered."
            )
        return value

    def validate_email(self, value):
        if User.objects.filter(email__iexact=value).exists():
            raise serializers.ValidationError(
                "This email is already registered."
            )
        return value

    @transaction.atomic
    def create(self, validated_data):

        username = validated_data.pop("username")
        email = validated_data.pop("email")
        password = validated_data.pop("password")

        user = User.objects.create_user(
            username=username,
            email=email,
            password=password,
        )

        agent = AgentProfile.objects.create(
            user=user,
            **validated_data
        )

        return agent


# =====================================================
# VISITOR PROFILE SERIALIZER
# =====================================================

class VisitorProfileSerializer(serializers.ModelSerializer):

    user = UserSerializer(read_only=True)

    class Meta:
        model = VisitorProfile
        fields = [
            "id",
            "user",
            "full_name",
            "phone_number",
            "created_at",
        ]

        read_only_fields = [
            "id",
            "user",
            "created_at",
        ]


# =====================================================
# VISITOR REGISTRATION SERIALIZER
# =====================================================

class VisitorRegistrationSerializer(serializers.ModelSerializer):

    username = serializers.CharField(write_only=True)
    email = serializers.EmailField(write_only=True)
    password = serializers.CharField(
        write_only=True,
        min_length=8,
        style={"input_type": "password"}
    )

    class Meta:
        model = VisitorProfile
        fields = [
            "username",
            "email",
            "password",
            "full_name",
            "phone_number",
        ]

    def validate_username(self, value):
        if User.objects.filter(username=value).exists():
            raise serializers.ValidationError(
                "This username is already registered."
            )
        return value

    def validate_email(self, value):
        if User.objects.filter(email__iexact=value).exists():
            raise serializers.ValidationError(
                "This email is already registered."
            )
        return value

    @transaction.atomic
    def create(self, validated_data):

        username = validated_data.pop("username")
        email = validated_data.pop("email")
        password = validated_data.pop("password")

        user = User.objects.create_user(
            username=username,
            email=email,
            password=password,
        )

        visitor = VisitorProfile.objects.create(
            user=user,
            **validated_data
        )

        return visitor


# =====================================================
# PROPERTY IMAGE SERIALIZER
# =====================================================

class PropertyImageSerializer(serializers.ModelSerializer):

    class Meta:
        model = PropertyImage
        fields = [
            "id",
            "image",
            "caption",
            "is_featured",
            "uploaded_at",
        ]

        read_only_fields = [
            "id",
            "uploaded_at",
        ]


# =====================================================
# AGENT INFORMATION ON PROPERTY LISTINGS
# =====================================================

class PropertyAgentSerializer(serializers.ModelSerializer):

    email = serializers.EmailField(
        source="user.email",
        read_only=True
    )

    class Meta:
        model = AgentProfile
        fields = [
            "id",
            "full_name",
            "phone_number",
            "address",
            "profile_picture",
            "email",
            "is_verified",
        ]


# =====================================================
# PROPERTY SERIALIZER
# =====================================================

class PropertySerializer(serializers.ModelSerializer):

    agent = serializers.PrimaryKeyRelatedField(
        read_only=True
    )

    agent_details = serializers.SerializerMethodField()

    images = PropertyImageSerializer(
        many=True,
        read_only=True
    )

    uploaded_images = serializers.ListField(
        child=serializers.ImageField(),
        write_only=True,
        required=False,
        allow_empty=True
    )

    full_address = serializers.CharField(read_only=True)

    country_name = serializers.CharField(
        source="country.name",
        read_only=True
    )

    state_name = serializers.CharField(
        source="state.name",
        read_only=True
    )

    region_name = serializers.CharField(
        source="region.name",
        read_only=True,
        allow_null=True
    )

    city_name = serializers.CharField(
        source="city.name",
        read_only=True
    )

    local_government_name = serializers.CharField(
        source="local_government.name",
        read_only=True,
        allow_null=True
    )

    class Meta:
        model = Property

        fields = [
            "id",
            "agent",
            "agent_details",

            "title",
            "description",
            "price",
            "currency",

            "property_type",
            "listing_type",

            "country",
            "country_name",

            "state",
            "state_name",

            "region",
            "region_name",

            "city",
            "city_name",

            "local_government",
            "local_government_name",

            "address",
            "full_address",

            "bedrooms",
            "bathrooms",
            "area",
            "area_unit",

            "status",
            "is_published",

            "images",
            "uploaded_images",

            "created_at",
            "updated_at",
        ]

        read_only_fields = [
            "id",
            "agent",
            "agent_details",
            "full_address",
            "is_published",
            "created_at",
            "updated_at",
        ]

    def get_agent_details(self, obj):
        try:
            return PropertyAgentSerializer(
                obj.agent.agent_profile
            ).data
        except AgentProfile.DoesNotExist:
            return None

    def validate(self, attrs):

        # Use existing values during partial updates.
        candidate = self.instance or Property()

        for field, value in attrs.items():
            if field != "uploaded_images":
                setattr(candidate, field, value)

        try:
            candidate.clean()
        except DjangoValidationError as error:
            if hasattr(error, "message_dict"):
                raise serializers.ValidationError(
                    error.message_dict
                )
            raise serializers.ValidationError(
                {"non_field_errors": error.messages}
            )

        return attrs

    @transaction.atomic
    def create(self, validated_data):

        images = validated_data.pop(
            "uploaded_images", []
        )

        request = self.context.get("request")

        if request is None or not request.user.is_authenticated:
            raise serializers.ValidationError(
                "Authentication is required."
            )

        if not AgentProfile.objects.filter(
            user=request.user
        ).exists():
            raise serializers.ValidationError(
                "Only registered agents can create properties."
            )

        property_obj = Property(
            agent=request.user,
            **validated_data
        )

        property_obj.full_clean()
        property_obj.save()

        for image in images:
            PropertyImage.objects.create(
                property=property_obj,
                image=image
            )

        return property_obj

    @transaction.atomic
    def update(self, instance, validated_data):

        images = validated_data.pop(
            "uploaded_images", []
        )

        for field, value in validated_data.items():
            setattr(instance, field, value)

        instance.full_clean()
        instance.save()

        for image in images:
            PropertyImage.objects.create(
                property=instance,
                image=image
            )

        return instance
