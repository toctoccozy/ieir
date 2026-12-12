<!doctype html>
<html lang="ja">

<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>ログイン | I･E･Iオンラインショップ</title>
    <meta name="description" content="I･E･Iオンラインショップへのログイン">
    <meta name="keywords" content="I･E･I,キャラフィネ,ムーミン,PREMICO,キャラクターグッズ,通販,ログイン">
    <!-- Tailwind CSS -->
    <script src="https://cdn.tailwindcss.com/3.4.1"></script>
    <script>
        tailwind.config = {
            theme: {
                extend: {
                    scrollbar: ['rounded']
                }
            }
        }
    </script>
    <!-- Custom CSS -->
    <link rel="stylesheet" href="/css/customization.css">
    <!-- Google Fonts -->
    <link
        href="https://fonts.googleapis.com/css2?family=Noto+Sans+JP:wght@300;400;500;700&family=Playfair+Display:wght@400;600;700&display=swap"
        rel="stylesheet">
    <!-- Alpine.js -->
    <script defer src="https://cdn.jsdelivr.net/npm/alpinejs@3.13.5/dist/cdn.min.js"></script>

    <style>
        /* プログレスバーのスタイル */
        .progress-step {
            position: relative;
            flex: 1;
        }

        .progress-step::after {
            content: '';
            position: absolute;
            top: 20px;
            left: 50%;
            width: 100%;
            height: 2px;
            background-color: #e5e7eb;
            z-index: -1;
        }

        .progress-step:last-child::after {
            display: none;
        }

        .progress-step.active .step-circle {
            background-color: #2C5282;
            color: white;
        }

        .progress-step.active~.progress-step .step-circle {
            background-color: white;
            color: #9ca3af;
        }

        .progress-step.completed .step-circle {
            background-color: #10b981;
            color: white;
        }

        .progress-step.active::after,
        .progress-step.completed::after {
            background-color: #2C5282;
        }

        span.atn {
            display: inline-block;
            margin: 10px 10px 10px 20px;
            padding: 0 0 0 34px;
            background: url(/img/icon_atn.png) no-repeat left center;
            color: #bd002c;
            line-height: 1.4;
        }

        input.atn {
            background: #fff8fa;
            border: 1px solid #bd002c;
        }
    </style>
</head>

<body class="bg-white">
    <div class="min-h-screen mw-full">
        <?php include public_path() . '/include/header_new.html'; ?>

        <!-- メインコンテンツ -->
        <main class="container mx-auto px-4 pb-32 max-w-2xl">
            <div class="px-6">
                <!-- ログインタイトル -->
                <div class="text-center mb-4">
                    <h1 class="text-2xl font-bold c-text-premico">ログイン</h1>
                    <p class="text-gray-600 text-sm mt-2">メールアドレスとパスワードを入力してください</p>
                </div>

                <!-- エラーメッセージエリア -->
                <div id="login_error"
                    class="bg-red-50 border border-red-200 text-red-700 px-4 py-3 rounded-lg mb-4 hidden">
                    <p class="text-sm">メールアドレスまたはパスワードが正しくありません</p>
                </div>

                <!-- フォーム -->
                <form method="POST" name="login" action="{{ route('login') }}" id="registerForm" class="space-y-2">
                    {{ csrf_field() }}

                    <!-- メールアドレス入力 -->
                    <div class="p-4">
                        <label for="email" class="block text-lg font-bold c-text-premico mb-3">
                            メールアドレス <span class="text-red-600 text-sm font-medium">※必須</span>
                        </label>
                        <input type="email" name="user_id" id="email" placeholder="example@email.com"
                            value="{{ old('user_id') ?? $user_id }}"
                            class="w-full pl-4 pr-4 py-2 border border-gray-300 rounded-lg focus:border-blue-500 focus:ring-2 focus:ring-blue-200 focus:outline-none transition-all duration-200 bg-white @error('user_id') atn @enderror"
                            required>
                        @error('user_id')
                            <span class="atn">
                                ※ {{ $message }}
                            </span>
                        @enderror
                        @error('user_auth')
                            <span class="atn">
                                ※ {{ $message }}
                            </span>
                        @enderror
                    </div>

                    <!-- パスワード入力 -->
                    <div class="p-4">
                        <label for="password" class="block text-lg font-bold c-text-premico mb-3">
                            パスワード <span class="text-red-600 text-sm font-medium">※必須</span>
                        </label>
                        <div class="relative">
                            <input type="password" name="password" id="password" placeholder="パスワードを入力"
                                value="{{ old('password') ?? $password }}"
                                class="w-full pl-4 pr-12 py-2 border border-gray-300 rounded-lg focus:border-blue-500 focus:ring-2 focus:ring-blue-200 focus:outline-none transition-all duration-200 bg-white @error('password') atn @enderror"
                                required>
                            <button type="button" id="togglePassword"
                                class="absolute right-3 top-1/2 -translate-y-1/2 text-gray-500 hover:text-gray-700">
                                <svg id="eyeOpen" class="w-5 h-5" fill="none" stroke="currentColor"
                                    viewBox="0 0 24 24">
                                    <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2"
                                        d="M15 12a3 3 0 11-6 0 3 3 0 016 0z"></path>
                                    <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2"
                                        d="M2.458 12C3.732 7.943 7.523 5 12 5c4.478 0 8.268 2.943 9.542 7-1.274 4.057-5.064 7-9.542 7-4.477 0-8.268-2.943-9.542-7z">
                                    </path>
                                </svg>
                                <svg id="eyeClosed" class="w-5 h-5 hidden" fill="none" stroke="currentColor"
                                    viewBox="0 0 24 24">
                                    <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2"
                                        d="M13.875 18.825A10.05 10.05 0 0112 19c-4.478 0-8.268-2.943-9.543-7a9.97 9.97 0 011.563-3.029m5.858.908a3 3 0 114.243 4.243M9.878 9.878l4.242 4.242M9.88 9.88l-3.29-3.29m7.532 7.532l3.29 3.29M3 3l3.59 3.59m0 0A9.953 9.953 0 0112 5c4.478 0 8.268 2.943 9.543 7a10.025 10.025 0 01-4.132 5.411m0 0L21 21">
                                    </path>
                                </svg>
                            </button>
                            @error('password')
                                <span class="atn">
                                    ※ {{ $message }}
                                </span>
                            @enderror
                        </div>
                    </div>

                    <!-- ログインボタン -->
                    <div class="mt-8">
                        <button type="button" onclick="validateLoginForm()"
                            class="w-full sm:w-[60%] sm:mx-auto c-btn-amber-gradient hover:opacity-80 text-white font-medium py-3 px-4 rounded-lg flex items-center justify-between gap-2 transition-all duration-200 shadow-md hover:shadow-lg">
                            <span class="flex-1 text-center">ログイン</span>
                            <svg class="w-4 h-4 flex-shrink-0" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                                <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M9 5l7 7-7 7">
                                </path>
                            </svg>
                        </button>
                    </div>

                    <!-- パスワードを忘れた方・新規登録リンク -->
                    <div class="text-center mt-6 pt-6 space-y-3">
                        <p>
                            <a href="/remind/index"
                                class="text-blue-600 text-sm hover:c-text-premico underline">パスワードを忘れた方はこちら</a>
                        </p>
                        <div class="pt-3">
                            <p class="text-gray-600">
                                新規登録は
                                <a href="/entry/index"
                                    class="text-blue-600 font-medium hover:c-text-premico underline">こちら</a>
                            </p>
                        </div>
                    </div>
                </form>
            </div>
        </main>

        <!-- フッターコンポーネント -->
        <?php include public_path() . '/include/footer_new.html'; ?>

    </div>

    <!-- JavaScript -->
    <script src="https://code.jquery.com/jquery-3.7.1.min.js"></script>
    <script src="https://cdn.jsdelivr.net/npm/slick-carousel@1.8.1/slick/slick.min.js"></script>
    <script src="/js/product.js"></script>
    <script src="/sys/js/common.js"></script>

    <script>
    // ハンバーガーメニュー機能
    document.addEventListener('DOMContentLoaded', function() {
        // パスワード表示/非表示切り替え機能
        const togglePassword = document.querySelector('#togglePassword');
        const passwordInput = document.querySelector('#password');
        const eyeOpen = document.querySelector('#eyeOpen');
        const eyeClosed = document.querySelector('#eyeClosed');

        if (togglePassword && passwordInput) {
            togglePassword.addEventListener('click', function() {
                const type = passwordInput.getAttribute('type') === 'password' ? 'text' : 'password';
                passwordInput.setAttribute('type', type);

                // アイコンの表示切り替え
                if (type === 'text') {
                    eyeOpen.classList.add('hidden');
                    eyeClosed.classList.remove('hidden');
                } else {
                    eyeOpen.classList.remove('hidden');
                    eyeClosed.classList.add('hidden');
                }
            });
        }

        // パスワード（確認用）表示/非表示切り替え機能
        const togglePasswordConfirm = document.querySelector('#togglePasswordConfirm');
        const passwordConfirmInput = document.querySelector('#password_confirm');
        const eyeOpenConfirm = document.querySelector('#eyeOpenConfirm');
        const eyeClosedConfirm = document.querySelector('#eyeClosedConfirm');

        if (togglePasswordConfirm && passwordConfirmInput) {
            togglePasswordConfirm.addEventListener('click', function() {
                const type = passwordConfirmInput.getAttribute('type') === 'password' ? 'text' : 'password';
                passwordConfirmInput.setAttribute('type', type);

                // アイコンの表示切り替え
                if (type === 'text') {
                    eyeOpenConfirm.classList.add('hidden');
                    eyeClosedConfirm.classList.remove('hidden');
                } else {
                    eyeOpenConfirm.classList.remove('hidden');
                    eyeClosedConfirm.classList.add('hidden');
                }
            });
        }
    });

    // ログインフォームバリデーション
    function validateLoginForm() {
        const email = document.getElementById('email').value;
        const password = document.getElementById('password').value;
        const loginError = document.getElementById('login_error');

        // エラーメッセージを一旦非表示にする
        loginError.classList.add('hidden');

        // 基本的なバリデーション
        if (!email || !password) {
            loginError.textContent = 'メールアドレスとパスワードを入力してください';
            loginError.classList.remove('hidden');
            return false;
        }
        // バリデーションが通った場合
        document.getElementById('registerForm').submit();
    }
    </script>

</body>

</html>
