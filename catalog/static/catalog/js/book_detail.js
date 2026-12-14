$(function() {
    const $starRating = $('#star-rating');
    const $ratingInput = $('#rating-input');
    const $reviewForm = $('#review-form');
    const $reviewAlert = $('#review-alert');
    const bookId = $reviewForm.data('book-id');
    
    // Star rating hover effect
    $starRating.on('mouseover', '.star', function() {
        const value = $(this).data('value');
        $starRating.find('.star').each(function() {
            if ($(this).data('value') <= value) {
                $(this).addClass('hover');
            } else {
                $(this).removeClass('hover');
            }
        });
    });
    
    $starRating.on('mouseout', '.star', function() {
        $starRating.find('.star').removeClass('hover');
    });
    
    // Star rating click
    $starRating.on('click', '.star', function() {
        const value = $(this).data('value');
        $ratingInput.val(value);
        $starRating.find('.star').each(function() {
            if ($(this).data('value') <= value) {
                $(this).addClass('selected');
            } else {
                $(this).removeClass('selected');
            }
        });
    });
    
    // Show alert helper
    function showAlert(message, type) {
        $reviewAlert.removeClass('d-none alert-success alert-danger').addClass('alert-' + type).text(message);
        setTimeout(function() {
            $reviewAlert.addClass('d-none');
        }, 3000);
    }
    
    // Submit review via AJAX
    $reviewForm.on('submit', function(e) {
        e.preventDefault();
        
        const rating = $ratingInput.val();
        if (!rating) {
            showAlert('Please select a rating.', 'danger');
            return;
        }
        
        const $btn = $('#submit-review-btn');
        $btn.prop('disabled', true).html('<span class="spinner-border spinner-border-sm me-1"></span>Submitting...');
        
        $.ajax({
            url: `/catalog/book/${bookId}/review/`,
            method: 'POST',
            data: {
                rating: rating,
                comment: $('#comment').val(),
                csrfmiddlewaretoken: $('input[name=csrfmiddlewaretoken]').val()
            },
            success: function(response) {
                if (response.success) {
                    showAlert(response.created ? 'Review submitted successfully!' : 'Review updated successfully!', 'success');
                    
                    // Update stats
                    $('#avg-rating-display').text(response.stats.avg_rating);
                    $('#review-count-display').text(response.stats.review_count);
                    
                    // Reload page to show updated review
                    setTimeout(function() {
                        location.reload();
                    }, 1000);
                } else {
                    showAlert(response.error || 'An error occurred.', 'danger');
                    $btn.prop('disabled', false).html('<i class="bi bi-send me-1"></i>Submit Review');
                }
            },
            error: function() {
                showAlert('An error occurred. Please try again.', 'danger');
                $btn.prop('disabled', false).html('<i class="bi bi-send me-1"></i>Submit Review');
            }
        });
    });
    
    // Delete review via AJAX
    $('#delete-review-btn').on('click', function() {
        if (!confirm('Are you sure you want to delete your review?')) {
            return;
        }
        
        const reviewId = $(this).data('review-id');
        
        $.ajax({
            url: `/catalog/review/${reviewId}/delete/`,
            method: 'POST',
            data: {
                csrfmiddlewaretoken: $('input[name=csrfmiddlewaretoken]').val()
            },
            success: function(response) {
                if (response.success) {
                    showAlert('Review deleted successfully!', 'success');
                    setTimeout(function() {
                        location.reload();
                    }, 1000);
                }
            },
            error: function() {
                showAlert('An error occurred. Please try again.', 'danger');
            }
        });
    });
});