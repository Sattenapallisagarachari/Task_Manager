from django.contrib.auth.models import User
from rest_framework import serializers

from .models import Project, ProjectMember, Task, TaskComment
from .permissions import can_edit_task, is_project_admin, is_project_member


class UserSummarySerializer(serializers.ModelSerializer):
    full_name = serializers.SerializerMethodField()

    class Meta:
        model = User
        fields = ['id', 'username', 'email', 'first_name', 'last_name', 'full_name']

    def get_full_name(self, obj):
        return obj.get_full_name() or obj.email


class ProjectMemberSerializer(serializers.ModelSerializer):
    user = UserSummarySerializer(read_only=True)

    class Meta:
        model = ProjectMember
        fields = ['id', 'user', 'role', 'joined_at']


class ProjectSerializer(serializers.ModelSerializer):
    owner = UserSummarySerializer(read_only=True)
    members = serializers.SerializerMethodField()
    member_count = serializers.SerializerMethodField()

    class Meta:
        model = Project
        fields = [
            'id',
            'name',
            'description',
            'owner',
            'members',
            'member_count',
            'created_at',
            'updated_at',
        ]

    def get_members(self, obj):
        memberships = obj.projectmember_set.select_related('user').order_by('user__email')
        return ProjectMemberSerializer(memberships, many=True).data

    def get_member_count(self, obj):
        return obj.projectmember_set.count()


class ProjectMemberWriteSerializer(serializers.Serializer):
    user_id = serializers.PrimaryKeyRelatedField(queryset=User.objects.all(), source='user')
    role = serializers.ChoiceField(choices=ProjectMember.ROLE_CHOICES, default='member')

    def validate(self, attrs):
        project = self.context['project']
        user = attrs['user']

        if project.owner_id == user.id or project.members.filter(id=user.id).exists():
            raise serializers.ValidationError({'user_id': 'User is already a member of this project.'})

        return attrs


class ProjectMemberRoleSerializer(serializers.ModelSerializer):
    class Meta:
        model = ProjectMember
        fields = ['role']


class TaskCommentSerializer(serializers.ModelSerializer):
    user = UserSummarySerializer(read_only=True)

    class Meta:
        model = TaskComment
        fields = ['id', 'user', 'content', 'created_at', 'updated_at']


class TaskSerializer(serializers.ModelSerializer):
    assigned_to_detail = UserSummarySerializer(source='assigned_to', read_only=True)
    created_by_detail = UserSummarySerializer(source='created_by', read_only=True)
    project_name = serializers.CharField(source='project.name', read_only=True)
    comment_count = serializers.SerializerMethodField()
    is_overdue = serializers.SerializerMethodField()

    class Meta:
        model = Task
        fields = [
            'id',
            'title',
            'description',
            'project',
            'project_name',
            'assigned_to',
            'assigned_to_detail',
            'created_by',
            'created_by_detail',
            'status',
            'priority',
            'due_date',
            'created_at',
            'updated_at',
            'comment_count',
            'is_overdue',
        ]
        read_only_fields = ['created_by', 'created_at', 'updated_at']

    def get_is_overdue(self, obj):
        return obj.is_overdue()

    def get_comment_count(self, obj):
        return obj.comments.count()

    def validate(self, attrs):
        request = self.context['request']
        project = attrs.get('project') or getattr(self.instance, 'project', None)
        assigned_to = attrs.get('assigned_to')

        if project is None:
            raise serializers.ValidationError({'project': 'Project is required.'})

        if not is_project_member(request.user, project):
            raise serializers.ValidationError({'project': 'You must be a member of this project.'})

        if assigned_to is not None and not is_project_member(assigned_to, project):
            raise serializers.ValidationError({'assigned_to': 'Assignee must be a member of this project.'})

        if request.method in ['PUT', 'PATCH'] and self.instance and not can_edit_task(request.user, self.instance):
            raise serializers.ValidationError('Only project admins or the task creator can edit this task.')

        if not is_project_admin(request.user, project) and assigned_to not in [None, request.user]:
            raise serializers.ValidationError({'assigned_to': 'Members can only assign tasks to themselves.'})

        return attrs

    def create(self, validated_data):
        validated_data['created_by'] = self.context['request'].user
        return super().create(validated_data)


class TaskDetailSerializer(TaskSerializer):
    comments = TaskCommentSerializer(many=True, read_only=True)

    class Meta(TaskSerializer.Meta):
        fields = TaskSerializer.Meta.fields + ['comments']
