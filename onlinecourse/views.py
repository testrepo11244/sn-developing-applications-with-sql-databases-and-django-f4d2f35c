from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.urls import reverse
from .models import Course, Lesson, Question, Choice, Submission, Learner


@login_required
def submit(request, course_id):
    course = get_object_or_404(Course, pk=course_id)
    learner = get_object_or_404(Learner, user=request.user)
    enrollment = get_object_or_404(LearnerEnrollment, learner=learner, course=course)
    submission = Submission.objects.create(enrollment=enrollment)
    selected_choice_ids = []
    for key, value in request.POST.items():
        if key.startswith('question_'):
            try:
                choice_id = int(value)
                selected_choice_ids.append(choice_id)
            except (ValueError, TypeError):
                continue
    if selected_choice_ids:
        choices = Choice.objects.filter(id__in=selected_choice_ids)
        submission.choices.add(*choices)
    submission.save()
    return redirect('onlinecourse:show_exam_result', course_id=course.id, submission_id=submission.id)


@login_required
def show_exam_result(request, course_id, submission_id):
    course = get_object_or_404(Course, pk=course_id)
    submission = get_object_or_404(Submission, pk=submission_id)
    learner = get_object_or_404(Learner, user=request.user)
    questions = Question.objects.filter(lesson__course=course)
    total_grade = 0
    earned_grade = 0
    results = []
    for question in questions:
        correct_choices = set(question.choice_set.filter(is_correct=True).values_list('id', flat=True))
        submitted_choices = set(
            submission.choices.filter(question=question).values_list('id', flat=True)
        )
        is_correct = submitted_choices == correct_choices
        if is_correct:
            earned_grade += question.grade
        total_grade += question.grade
        results.append({
            'question': question,
            'submitted_choices': submission.choices.filter(question=question),
            'correct_choices': question.choice_set.filter(is_correct=True),
            'is_correct': is_correct,
        })
    score_percentage = (earned_grade / total_grade * 100) if total_grade > 0 else 0
    is_passed = score_percentage >= 70
    context = {
        'course': course,
        'submission': submission,
        'results': results,
        'earned_grade': earned_grade,
        'total_grade': total_grade,
        'score_percentage': round(score_percentage, 1),
        'is_passed': is_passed,
    }
    return render(request, 'onlinecourse/exam_result.html', context)