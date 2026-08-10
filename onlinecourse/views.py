from django.shortcuts import render, get_object_or_404, redirect
from django.contrib.auth.decorators import login_required
from .models import Course, Lesson, Question, Choice, Submission, Learner, Enrollment

@login_required
def submit(request, course_id):
    course = get_object_or_404(Course, pk=course_id)
    # Ensure the learner is enrolled in the course
    enrollment = get_object_or_404(Enrollment, course=course, learner=request.user)
    if request.method == 'POST':
        submission = Submission.objects.create(course=course, learner=request.user)
        # Collect selected choices from the exam form
        for lesson in course.lesson_set.all():
            selected_choice_id = request.POST.get(f'choice_{lesson.id}')
            if selected_choice_id:
                choice = Choice.objects.get(id=selected_choice_id)
                submission.choices.add(choice)
        submission.save()
        return redirect('onlinecourse:show_exam_result', course_id=course.id, submission_id=submission.id)
    # GET request: display exam form with all questions
    context = {
        'course': course,
        'enrollment': enrollment,
        'lessons': course.lesson_set.all()
    }
    return render(request, 'onlinecourse/exam.html', context)

@login_required
def show_exam_result(request, course_id, submission_id):
    course = get_object_or_404(Course, pk=course_id)
    submission = get_object_or_404(Submission, pk=submission_id, learner=request.user)
    # Verify the user is enrolled (is_enrolled check)
    enrollment = get_object_or_404(Enrollment, course=course, learner=request.user)
    # Calculate score
    total_questions = 0
    correct_answers = 0
    for lesson in course.lesson_set.all():
        for question in lesson.question_set.all():
            total_questions += 1
            if question.is_correct(submission.choices.all()):
                correct_answers += 1
    score = correct_answers
    total = total_questions
    passing = score >= (total * 0.7) if total > 0 else False
    context = {
        'course': course,
        'submission': submission,
        'score': score,
        'total': total,
        'passing': passing,
        'enrollment': enrollment,
    }
    return render(request, 'onlinecourse/exam_result.html', context)