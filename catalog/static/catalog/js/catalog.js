// eLibrary catalog — filters, search

$(function () {
    'use strict';

    // 1. Cache DOM elements for performance
    var $form = $('#catalog-filters');
    var $searchInput = $('#filter-q');
    var $clearSearch = $('#clear-search');
    var $inStockCheckbox = $('#filter-instock');
    var $hiddenInStock = $form.find('input[name="in_stock"]');
    var $hiddenCategory = $form.find('input[name="category"]');
    var typingTimer;

    // 2. Search (waits 300ms after typing stops)
    $searchInput.on('input', function () {
        var val = $(this).val();
        
        // Show or hide the clear (X) button
        if (val.length > 0) {
            $clearSearch.removeAttr('hidden');
        } else {
            $clearSearch.attr('hidden', 'hidden');
        }
        
        clearTimeout(typingTimer);
        typingTimer = setTimeout(function () {
            $form.find('input[name="page"]').val(1); // Reset to page 1 on new search
            $form.submit();
        }, 750); // 750ms delay, change to edit the delay
    });

    // Clear search button click
    $clearSearch.on('click', function () {
        $searchInput.val('').focus();
        $clearSearch.attr('hidden', 'hidden');
        $form.find('input[name="page"]').val(1);
        $form.submit();
    });

    // 3. Instant apply on dropdown changes (sort, per_page)
    $form.find('select').on('change', function () {
        $form.find('input[name="page"]').val(1);
        $form.submit();
    });

    // 4. Category chip clicks
    $('.cat-chip').on('click', function () {
        var slug = $(this).data('category');
        $hiddenCategory.val(slug);
        $form.find('input[name="page"]').val(1);
        $form.submit();
    });

    // 5. In-stock checkbox sync
    $inStockCheckbox.on('change', function () {
        $hiddenInStock.val($(this).is(':checked') ? '1' : '0');
        $form.find('input[name="page"]').val(1);
        $form.submit();
    });

    //Restore focus to search box after page reload if it has a value
    if ($searchInput.val().length > 0) {
        $searchInput.focus();
        // Move cursor to the end of the existing text
        var len = $searchInput.val().length;
        $searchInput[0].setSelectionRange(len, len);
    }
});