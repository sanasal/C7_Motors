(function ($) {
    "use strict";

    // Spinner
    var spinner = function () {
        setTimeout(function () {
            if ($('#spinner').length > 0) {
                $('#spinner').removeClass('show');
            }
        }, 1);
    };
    spinner(0);
    
    
    // Initiate the wowjs
    new WOW().init();

})(jQuery);

function toggleReadMore(button) {

    const article = button.closest('.c7-article-content');

    if (!article) {
        return;
    }

    const moreText = article.querySelector('.more-text');

    if (!moreText) {
        return;
    }

    const isOpen = moreText.classList.contains('show');

    if (isOpen) {
        moreText.classList.remove('show');

        button.textContent =
            button.getAttribute('data-more-text');

    } else {
        moreText.classList.add('show');

        button.textContent =
            button.getAttribute('data-less-text');
    }
}


window.addEventListener('scroll', function () {

    const navbar = document.querySelector('.navbar');

    if (window.scrollY > 50) {
        navbar.classList.add('scrolled');
    } else {
        navbar.classList.remove('scrolled');
    }

});


'use strict';

(function ($) {

    /*------------------
        Preloader
    --------------------*/
    $(window).on('load', function () {
        $(".loader").fadeOut();
        $("#preloder").delay(200).fadeOut("slow");
    });


    /*--------------------------
        Background Set
    ----------------------------*/
    $('.set-bg').each(function () {
        var bg = $(this).data('setbg');
        $(this).css('background-image', 'url(' + bg + ')');
    });


    // Canvas Menu
    $(".canvas__open").on('click', function () {
        $(".offcanvas-menu-wrapper").addClass("active");
        $(".offcanvas-menu-overlay").addClass("active");
    });


    $(".offcanvas-menu-overlay").on('click', function () {
        $(".offcanvas-menu-wrapper").removeClass("active");
        $(".offcanvas-menu-overlay").removeClass("active");
    });

})(jQuery);


/* =====================================================
   CSRF COOKIE
   ===================================================== */

function getCookie(name) {

    let cookieValue = null;

    if (document.cookie && document.cookie !== '') {

        const cookies = document.cookie.split(';');

        for (let i = 0; i < cookies.length; i++) {

            const cookie = cookies[i].trim();

            if (
                cookie.substring(0, name.length + 1) ===
                (name + '=')
            ) {

                cookieValue =
                    decodeURIComponent(
                        cookie.substring(name.length + 1)
                    );

                break;
            }
        }
    }

    return cookieValue;
}


const csrftoken = getCookie('csrftoken');

/* =====================================================
   NAVBAR SCROLL
   ===================================================== */

window.addEventListener('scroll', function () {

    const navbar =
        document.querySelector('.navbar');


    if (!navbar) {
        return;
    }


    if (window.scrollY > 50) {

        navbar.classList.add('scrolled');

    } else {

        navbar.classList.remove('scrolled');

    }

});
