
from django import forms
from .models import Review


class ReviewForm(forms.ModelForm):

    class Meta:
        model = Review
        fields = ['rating', 'comment']

        widgets = {
            'rating': forms.Select(
                attrs={'class': 'review-rating'}
            ),
            'comment': forms.Textarea(
                attrs={
                    'class': 'review-comment',
                    'placeholder': 'Share your thoughts about this title...',
                    'rows': 4,
                }
            ),
        }

    def clean_comment(self):
        comment = self.cleaned_data['comment'].strip()

        if len(comment) < 5:
            raise forms.ValidationError(
                'Your review must contain at least 5 characters.'
            )

        return comment
