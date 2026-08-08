$(document).ready(function () {

    // --- تنظیمات CSRF Token برای جنگو ---
    function getCookie(name) {
        let cookieValue = null;
        if (document.cookie && document.cookie !== '') {
            const cookies = document.cookie.split(';');
            for (let i = 0; i < cookies.length; i++) {
                const cookie = cookies[i].trim();
                if (cookie.substring(0, name.length + 1) === (name + '=')) {
                    cookieValue = decodeURIComponent(cookie.substring(name.length + 1));
                    break;
                }
            }
        }
        return cookieValue;
    }

    const csrftoken = getCookie('csrftoken');

    function getCSRFToken() {
        return $('input[name="csrfmiddlewaretoken"]').first().val();
    }

    // اضافه کردن اتوماتیک توکن به تمام درخواست‌های Ajax
    $.ajaxSetup({
        beforeSend: function (xhr, settings) {
            if (!(/^(GET|HEAD|OPTIONS|TRACE)$/i.test(settings.type)) && !this.crossDomain) {
                xhr.setRequestHeader("X-CSRFToken", csrftoken);
            }
        }
    });

    // تابع مجزا برای مدیریت حذف بصری کارت پست در صفحه ذخیره‌شده‌ها
    function handleUnsaveVisuals(postId) {
        // پیدا کردن کارت پست بر اساس ساختار آی‌دی داینامیک موجود در HTML شما
        const cardBox = $('#post-card-' + postId);

        // بررسی اینکه آیا در صفحه لیست ذخیره‌شده‌ها هستیم؟
        if (window.location.pathname.includes('saved') || window.location.pathname.includes('show_saved')) {
            // محو کردن آرام کارتِ پستی که از حالت ذخیره خارج شده است
            cardBox.fadeOut(350, function () {
                $(this).remove();

                // اگر هیچ پست دیگری با کلاس post-card-box در صفحه باقی نمانده بود، پیغام خالی بودن را تزریق کن
                if ($('.post-card-box').length === 0) {
                    $('#post-list').html(`
                    <div class="central-meta item text-center p-5">
                        <p class="text-muted" style="text-align: center; padding: 40px; color: #6c757d;">هنوز هیچ پستی را ذخیره نکرده‌اید.</p>
                    </div>
                `);
                }
            });
        }
    }

    // --- 1. بارگذاری پست‌های بیشتر ---
    let page = 2;
    let loading = false;

    $(document).on('click', '#load-more', function () {
        if (loading) return;
        loading = true;
        const btn = $(this);
        btn.text('در حال بارگذاری...').prop('disabled', true);

        let url = location.pathname + location.search;
        if (url.includes('page=')) {
            url = url.split('page=')[0];
        }
        url += (url.includes('?') ? '&' : '?') + 'page=' + page;

        $.ajax({
            url: url,
            headers: {'X-Requested-With': 'XMLHttpRequest'},
            success: function (data) {
                if (data.trim() === '' || data.includes('هنوز پستی منتشر نشده')) {
                    btn.text('همه پست‌ها بارگذاری شدند').prop('disabled', true);
                } else {
                    $('#post-list').append(data);
                    page++;
                    btn.text('بارگذاری بیشتر').prop('disabled', false);
                }
                loading = false;
            },
            error: function () {
                alert('خطا در بارگذاری پست‌ها!');
                btn.text('بارگذاری بیشتر').prop('disabled', false);
                loading = false;
            }
        });
    });
    // // --- 2. ارسال کامنت ---
    // $(document).on('submit', '.comment-form', function (e) {
    //     e.preventDefault();
    //     const form = $(this);
    //     const postUrl = form.data('url'); // گرفتن آدرس از HTML
    //     const textarea = form.find('textarea');
    //     const body = textarea.val().trim();
    //     if (!body) {
    //         alert('کامنت نمی‌تونه خالی باشه!');
    //         return;
    //     }
    //
    //     $.ajax({
    //         url: postUrl,
    //         method: 'POST',
    //         data: form.serialize(),
    //         success: function (response) {
    //             if (response.status === 'success') {
    //                 const username = response.comment.user;
    //                 const avatar = response.comment.avatar;
    //                 const commentBody = response.comment.body;
    //                 const newComment = `
    //         <li>
    //                 <div class="comet-avatar">
    //                     <img src="${avatar}" alt="${username}" style="width: 40px; height: 40px; object-fit: cover; border-radius: 50%;">
    //                 </div>
    //                 <div class="we-comment">
    //                     <div class="coment-head">
    //                         <h5><a href="${userUrl}" title="">${username}</a></h5>
    //                         <span>همین الان</span>
    //                         <a class="we-reply" href="#" title="پاسخ"><i class="fa fa-reply"></i></a>
    //                     </div>
    //                     <p>${commentBody.replace(/\n/g, '<br>')}</p>
    //                 </div>
    //             </li>`;
    //                 form.closest('li.post-comment').before(newComment);
    //                 textarea.val('');
    //                 form.closest('.we-comet').find('.showmore').remove();
    //             } else {
    //                 alert('خطا: ' + response.message);
    //             }
    //         },
    //         error: function (xhr) {
    //             alert('خطا در ارسال کامنت! وضعیت: ' + xhr.status);
    //         }
    //     });
    // });
    $(document).on('submit', '.comment-form', function (e) {
        e.preventDefault();
        const form = $(this);
        // اصلاح گرفتن داینامیک url از فرم؛ اگر فرم دیتا نداشت، خودش بر اساس آی‌دی پست آدرس می‌سازد
        const postUrl = form.data('url') || `/social/post/${form.data('post-id')}/comments/`;
        const textarea = form.find('textarea');
        const body = textarea.val().trim();

        if (!body) {
            alert('کامنت نمی‌تونه خالی باشه!');
            return;
        }

        const csrfToken = form.find('input[name="csrfmiddlewaretoken"]').val();

        $.ajax({
            url: postUrl,
            method: 'POST',
            data: {
                'body': body,
                'csrfmiddlewaretoken': csrfToken
            },
            success: function (response) {
                if (response.status === 'success') {
                    const username = response.comment.user;
                    const finalUserUrl = response.comment.user_url || '#';
                    const avatar = response.comment.avatar; // آدرس کاملی که جنگو بالا می‌سازد
                    const commentBody = response.comment.body;

                    // ساختار دقیق و مو به مو قالب شما بدون یک ذره جابجایی تگ‌ها
                    const newComment = `
                <li>
                    <div class="comet-avatar">
                        <img src="${avatar}" alt="" style="width: 35px; height: 35px; object-fit: cover;">
                    </div>
                    <div class="we-comment">
                        <div class="coment-head">
                            <h5>
                                <a href="${finalUserUrl}" title="">${username}</a>
                            </h5>
                            <span>همین الان</span>
                        </div>
                        <p>${commentBody.replace(/\n/g, '<br>')}</p>
                    </div>
                </li>`;

                    // تزریق کامنت جدید دقیقاً قبل از فیلد ورودی کامنت
                    form.closest('li.post-comment').before(newComment);

                    // خالی کردن تکست‌اریا
                    textarea.val('');
                } else {
                    alert('خطا: ' + response.message);
                }
            },
            error: function (xhr) {
                alert('خطا در ارسال کامنت! وضعیت: ' + xhr.status);
            }
        });
    });

    // --- 3. لایک کردن پست ---
    $(document).on('click', '.like-btn', function (e) {
        e.preventDefault();
        const btn = $(this);
        const postId = btn.data('post-id');
        const postUrl = btn.data('url'); // گرفتن آدرس از HTML
        const heartIcon = btn.find('i');
        const likesCountIns = btn.find('.likes-count');

        $.ajax({
            url: postUrl,
            method: 'POST',
            data: {
                'post_id': postId,
                'csrfmiddlewaretoken': getCSRFToken()
            },
            success: function (response) {
                if (response.likes_count !== undefined) {
                    likesCountIns.text(response.likes_count);
                    if (response.liked) {
                        heartIcon.removeClass('fa-regular').addClass('fa-solid liked').css('color', '#ff3b30');
                    } else {
                        heartIcon.removeClass('fa-solid liked').addClass('fa-regular').css('color', '');
                    }
                } else if (response.error) {
                    alert(response.error);
                }
            },
            error: function (xhr) {
                if (xhr.status === 403) {
                    alert('برای لایک کردن باید وارد حساب کاربری خود شوید.');
                } else {
                    alert('خطایی رخ داد، لطفاً دوباره تلاش کنید.');
                }
            }
        });
    });

    // --- اسلایدر پست ---
    const sliderState = {};

    $(document).on('click', '.slider-btn', function (e) {
        e.preventDefault();
        e.stopPropagation(); // جلوی باز شدن لینک پست هنگام کلیک روی دکمه را می‌گیرد

        const postId = $(this).data('post-id');
        const direction = parseInt($(this).data('direction'));

        const wrapper = document.getElementById('slider-' + postId);
        if (!wrapper) return;
        const total = wrapper.children.length;

        if (sliderState[postId] === undefined) sliderState[postId] = 0;

        sliderState[postId] += direction;

        // ایجاد حالت چرخشی (لوپ) روی عکس‌ها
        if (sliderState[postId] < 0) sliderState[postId] = total - 1;
        if (sliderState[postId] >= total) sliderState[postId] = 0;

        // 🌟 تغییر اصلی اینجاست: چون قالب RTL است، فاکتور ضرب باید مثبت (100) باشد تا عکس‌های بعدی نمایان شوند.
        wrapper.style.transform = `translateX(${sliderState[postId] * 100}%)`;

        const counter = document.getElementById('counter-' + postId);
        if (counter) counter.textContent = `${sliderState[postId] + 1} / ${total}`;
    });
    // --- 4. ذخیره کردن پست ---
    $(document).on('click', '.save-btn', function (e) {
        e.preventDefault();
        const btn = $(this);
        const postId = btn.data('post-id');
        const postUrl = btn.data('url'); // گرفتن آدرس از HTML
        const bookmarkIcon = btn.find('i');

        $.ajax({
            url: postUrl,
            method: 'POST',
            data: {
                'post_id': postId,
                'csrfmiddlewaretoken': getCSRFToken()
            },
            success: function (response) {
                if (response.status === 'saved') {
                    // هماهنگ با کلاس و رنگ مشکی موجود در تمپلیت شما
                    bookmarkIcon.removeClass('fa-regular').addClass('fa-solid saved').css('color', '#000000');
                } else if (response.status === 'unsaved') {
                    // برگشت به حالت توخالی و حذف استایل رنگ مشکی
                    bookmarkIcon.removeClass('fa-solid saved').addClass('fa-regular').css('color', '');

                    // فراخوانی تابع مجزا برای حذف کارت پست از روی صفحه
                    handleUnsaveVisuals(postId);
                }
            },
            error: function (xhr) {
                if (xhr.status === 402 || xhr.status === 403) {
                    alert('برای ذخیره کردن پست ابتدا باید وارد حساب کاربری خود شوید.');
                } else {
                    alert('خطایی رخ داد، لطفاً دوباره تلاش کنید.');
                }
            }
        });
    });
    $(document).on('click', '.delete-post-btn', function (e) {
        e.preventDefault();
        const btn = $(this);

        // خواندن آدرس حذف مستقیما از href خود تگ a
        const deleteUrl = btn.attr('href');

        Swal.fire({
            title: 'مطمئنی میخوای حذف کنی؟',
            text: "بعد از حذف، قابل بازگشت نیست!",
            icon: 'warning',
            showCancelButton: true,
            confirmButtonText: 'بله حذف کن',
            cancelButtonText: 'انصراف'
        }).then((result) => {
            if (result.isConfirmed) {
                $.ajax({
                    url: deleteUrl,
                    type: 'POST',
                    headers: {'X-CSRFToken': $('input[name=csrfmiddlewaretoken]').val()},
                    success: function (response) {
                        if (response.status === 'success') {
                            btn.closest('.central-meta.item').fadeOut(300, function () {
                                $(this).remove();
                            });
                            Swal.fire('حذف شد!', response.message, 'success');
                        } else {
                            Swal.fire('خطا', response.message, 'error');
                        }
                    },
                    error: function () {
                        Swal.fire('خطا', 'ارتباط با سرور برقرار نشد', 'error');
                    }
                });
            }
        });
    });
    $(document).on('click', '#follow-button', function (e) {
        e.preventDefault();
        var btn = $(this);
        var userId = btn.data('id');
        var followUrl = btn.data('url'); // خواندن آدرس از data-url

        $.post(followUrl, {
            id: userId,
            csrfmiddlewaretoken: getCSRFToken()
        }, function (data) {
            if (data.follow !== undefined) {
                btn.text(data.follow ? 'آنفالو کردن' : 'فالو کردن');
                $('#follower-count').text(data.followers_count + ' دنبال کننده');
            } else if (data.error) {
                alert(data.error);
            }
        }).fail(function () {
            alert('خطا در برقراری ارتباط با سرور');
        });
    });

    function setupImageUpload(inputId, fieldName, targetSelector) {
        $(document).on('change', inputId, function () {
            let file = this.files[0];
            if (!file) return;

            let inputElement = $(this);
            let uploadUrl = inputElement.data('url'); // خوندن آدرس از HTML

            let formData = new FormData();
            formData.append(fieldName, file);
            // گرفتن توکن امنیتی از یکی از فرم‌های داخل صفحه
            formData.append('csrfmiddlewaretoken', $('input[name=csrfmiddlewaretoken]').val());

            $.ajax({
                url: uploadUrl,
                type: "POST",
                data: formData,
                contentType: false,
                processData: false,
                success: function (data) {
                    if (data.status === 'success') {
                        // اضافه کردن زمان به انتهای آدرس برای جلوگیری از کش شدن عکس قدیمی
                        $(targetSelector).attr('src', data.url + '?' + new Date().getTime());
                    } else {
                        alert('خطا در آپلود عکس');
                    }
                },
                error: function () {
                    alert('خطا در ارتباط با سرور');
                }
            });
        });
    }

    // فراخوانی تابع برای کاور
    setupImageUpload('#upload-cover', 'background_image', '.cover-image');

    // فراخوانی تابع برای آواتار
    setupImageUpload('#upload-avatar', 'photo', '.user-avatar img');


});