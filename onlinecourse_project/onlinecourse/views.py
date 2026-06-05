from django.shortcuts import render, get_object_or_404, redirect
from django.contrib.auth.decorators import login_required
from .models import Course, Lesson, Question, Choice, Submission


def index(request):
    course_list = Course.objects.all()
    return render(request, 'onlinecourse/index.html', {'course_list': course_list})


def course_details(request, course_id):
    course = get_object_or_404(Course, pk=course_id)
    lessons = Lesson.objects.filter(course=course)
    return render(request, 'onlinecourse/course_details_bootstrap.html', {
        'course': course,
        'lessons': lessons
    })


@login_required
def submit(request, course_id, lesson_id):
    if request.method == 'POST':
        lesson = get_object_or_404(Lesson, pk=lesson_id)
        selected_choice_ids = request.POST.getlist('choice')

        submission = Submission.objects.create(
            user=request.user,
            lesson=lesson
        )

        selected_choices = Choice.objects.filter(id__in=selected_choice_ids)
        submission.choices.set(selected_choices)
        submission.save()

        return redirect(
            'onlinecourse:show_exam_result',
            course_id=course_id,
            submission_id=submission.id
        )

    return redirect('onlinecourse:course_details', course_id=course_id)


@login_required
def show_exam_result(request, course_id, submission_id):
    course = get_object_or_404(Course, pk=course_id)
    submission = get_object_or_404(Submission, pk=submission_id)
    selected_choices = submission.choices.all()

    questions = Question.objects.filter(lesson=submission.lesson)
    total_score = 0
    total_grade = 0
    exam_results = []

    for question in questions:
        total_grade += question.grade
        correct_choices = Choice.objects.filter(question=question, is_correct=True)
        user_choices = selected_choices.filter(question=question)

        is_correct = set(correct_choices) == set(user_choices)

        if is_correct:
            total_score += question.grade

        exam_results.append({
            'question': question,
            'user_choices': user_choices,
            'correct_choices': correct_choices,
            'is_correct': is_correct
        })

    percentage = 0
    if total_grade > 0:
        percentage = round((total_score / total_grade) * 100, 2)

    return render(request, 'onlinecourse/exam_result_bootstrap.html', {
        'course': course,
        'submission': submission,
        'exam_results': exam_results,
        'total_score': total_score,
        'total_grade': total_grade,
        'percentage': percentage,
        'passed': percentage >= 70
    })
