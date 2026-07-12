from rest_framework import serializers
from .models import Poll, Choice, Vote


class ChoiceSerializer(serializers.ModelSerializer):
    class Meta:
        model = Choice
        fields = ["id", "text"]

# Poll serializer with writable nested choices
class PollSerializer(serializers.ModelSerializer):
    choices = ChoiceSerializer(many=True)
    owner = serializers.ReadOnlyField(source="owner.username")

    class Meta:
        model = Poll
        fields = ["id", "question", "description", "owner", "is_closed", "created_at", "choices"]
        read_only_fields = ["is_closed", "created_at"]

    def validate_choices(self, value):
        if len(value) < 2:
            raise serializers.ValidationError("Un sondaggio deve avere almeno 2 opzioni.")
        return value

    def create(self, validated_data):
        choices_data = validated_data.pop("choices")
        poll = Poll.objects.create(**validated_data)
        for choice_data in choices_data:
            Choice.objects.create(poll=poll, **choice_data)
        return poll

    def update(self, instance, validated_data):
        # a new choices list replaces the existing choices
        choices_data = validated_data.pop("choices", None)
        instance.question = validated_data.get("question", instance.question)
        instance.description = validated_data.get("description", instance.description)
        instance.save()
        if choices_data is not None:
            instance.choices.all().delete()
            for choice_data in choices_data:
                Choice.objects.create(poll=instance, **choice_data)
        return instance


class VoteSerializer(serializers.ModelSerializer):
    class Meta:
        model = Vote
        fields = ["id", "choice"]

    def validate(self, data):
        poll = self.context["poll"]
        user = self.context["request"].user
        choice = data["choice"]

        if choice.poll_id != poll.id:
            raise serializers.ValidationError("La scelta non appartiene a questo sondaggio.")
        if poll.is_closed:
            raise serializers.ValidationError("Questo sondaggio è chiuso: non si può più votare.")
        if Vote.objects.filter(user=user, poll=poll).exists():
            raise serializers.ValidationError("Hai già votato in questo sondaggio.")
        return data

# A choice with its vote count, for the results endpoint
class ChoiceResultSerializer(serializers.ModelSerializer):
    votes_count = serializers.IntegerField(source="votes.count", read_only=True)

    class Meta:
        model = Choice
        fields = ["id", "text", "votes_count"]


class PollResultsSerializer(serializers.ModelSerializer):
    choices = ChoiceResultSerializer(many=True, read_only=True)
    total_votes = serializers.IntegerField(source="votes.count", read_only=True)

    class Meta:
        model = Poll
        fields = ["id", "question", "is_closed", "total_votes", "choices"]
