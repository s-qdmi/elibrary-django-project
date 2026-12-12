// Functionality for the next/previous page buttons
$(function () {
    'use strict';

    var $prev = $('.catalog-pager__step[rel="prev"]');
    var $next = $('.catalog-pager__step[rel="next"]');

    // Single-page catalog: nothing to turn.
    if (!$prev.length && !$next.length) return;
});