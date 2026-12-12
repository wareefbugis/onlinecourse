from django.shortcuts import render, get_object_or_404, redirect
from .models import Course, Enrollment, Question, Choice, Submission


def submit(request, course_id):
    course = get_object_or_404(Course, pk=course_id)
    enrollment = Enrollment.objects.get(user=request.user, course=course)

    selected_ids = []
    for key in request.POST:
        if key.startswith('choice'):
            selected_ids.append(int(request.POST[key]))

    submission = Submission.objects.create(enrollment=enrollment)
    submission.choices.set(selected_ids)

    return redirect('onlinecourse:show_exam_result', course_id=course.id, submission_id=submission.id)


def show_exam_result(request, course_id, submission_id):
    course = get_object_or_404(Course, pk=course_id)
    submission = get_object_or_404(Submission, pk=submission_id)
    selected_ids = list(submission.choices.values_list('id', flat=True))

    total_score = 0
    max_score = 0
    for question in course.question_set.all():
        max_score += question.grade
        question_choice_ids = list(question.choice_set.values_list('id', flat=True))
        user_selected_for_q = [cid for cid in selected_ids if cid in question_choice_ids]
        if question.is_get_score(user_selected_for_q):
            total_score += question.grade

    grade = int((total_score / max_score) * 100) if max_score > 0 else 0

    context = {
        'course': course,
        'selected_ids': selected_ids,
        'grade': grade,
    }
    return render(request, 'onlinecourse/exam_result_bootstrap.html', context)
