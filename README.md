# 10-pjt — ThRead

책을 보고 독서 기록을 남기는 Django 프로젝트다. 이번에는 페이지를 새로고침하지 않고 팔로우, 좋아요, 댓글, 장르 필터가 바뀌도록 구현했다.

09-pjt도 확인했지만 HTML과 JavaScript만으로 동작하는 구조라 이번 과제의 회원, 쓰레드, 댓글 모델을 그대로 이어 쓰기는 어려웠다. 그래서 이번에 제공된 `skeleton`을 바탕으로 작업했다. 심화인 AI 도서 추천은 제외했다.

## 실행 방법

Python 3.11 이상에서 실행할 수 있다. 실제 실행과 테스트는 Python 3.12, Django 5.2.8에서 확인했다.

`pjt_10` 폴더에서 아래 순서대로 실행한다. PowerShell 기준이며, 가상환경을 활성화하지 않아도 된다.

```powershell
python -m venv .venv
.venv\Scripts\python -m pip install -r skeleton/requirements.txt
.venv\Scripts\python skeleton/manage.py migrate
.venv\Scripts\python skeleton/manage.py loaddata categories books
.venv\Scripts\python skeleton/manage.py seed_demo
.venv\Scripts\python skeleton/manage.py runserver
```

접속 주소: http://127.0.0.1:8000/books/

초기 데이터는 장르 7개, 도서 947권이다. `seed_demo`는 로컬 확인용 계정 두 개와 쓰레드, 댓글을 만든다. 이미 있는 계정의 비밀번호나 작성 내용은 덮어쓰지 않는다.

| 아이디 | 초기 비밀번호 | 용도 |
| --- | --- | --- |
| reader | readbook1027! | 팔로우, 좋아요, 댓글 테스트 |
| bookmate | readbook1027! | 쓰레드 작성자 |

`reader`로 로그인하고 `bookmate`의 프로필이나 첫 번째 도서의 쓰레드에 들어가면 바로 확인할 수 있다. 새로 회원가입해서 사용해도 된다. API 키는 필요하지 않다. 기존 쓰레드 작성 코드에 있던 이미지 생성 호출은 필수 기능과 관계없어 실행 경로에서 뺐다.

## 구현한 내용

| 번호 | 기능 | 동작 |
| --- | --- | --- |
| F1001 | 유저 팔로우 | 프로필에서 팔로우/취소, 팔로워 수 즉시 변경. 자기 자신은 팔로우 불가 |
| F1002 | 쓰레드 좋아요 | 버튼을 누르면 좋아요 상태와 개수가 바로 변경 |
| F1003 | 댓글 작성·삭제 | 작성하면 목록에 추가되고, 삭제하면 해당 댓글만 사라짐. 본인 댓글만 삭제 가능 |
| F1004 | 도서 장르 필터 | 처음에는 전체 도서 표시. 장르를 누르면 해당 도서만 표시하고 전체 버튼으로 복구 |

네 기능 모두 Axios로 요청하고 JSON 응답을 받아 필요한 DOM만 수정했다. 팔로우, 좋아요, 댓글은 로그인한 사용자만 요청할 수 있고, 장르 필터는 로그인 없이 사용할 수 있다. 기존 회원가입, 로그인, 로그아웃과 쓰레드 작성·수정·삭제도 사용할 수 있다.

댓글은 공백이나 100자를 넘는 내용을 서버에서 거른다. 화면에서 삭제 버튼을 숨기는 것에 더해 서버에서도 작성자를 검사했다. 잘못된 도서와 쓰레드 조합은 404로 처리한다. POST 요청에는 CSRF 토큰을 함께 보냈고, 댓글 내용은 `textContent`로 넣어서 HTML로 실행되지 않게 했다.

요청 중에는 버튼을 잠시 비활성화하고, 실패하면 화면에 오류 메시지를 표시했다. 장르를 빠르게 바꿀 때 먼저 보낸 응답이 나중에 도착해도 마지막으로 선택한 결과가 유지되게 했다.

## 실행 화면

### 도서 목록과 장르 필터 (F1004)

![전체 도서 목록](screenshots/01-books-all.png)
![경제 경영 필터](screenshots/02-category-filter.png)

### 팔로우 전후 (F1001)

![팔로우 전](screenshots/03-follow-before.png)
![팔로우 후](screenshots/04-follow-after.png)

### 좋아요와 댓글 작성·삭제 (F1002, F1003)

![좋아요와 댓글 작성 전](screenshots/05-thread-before.png)
![좋아요와 댓글 작성 후](screenshots/06-like-comment-created.png)
![본인 댓글 삭제 후](screenshots/07-comment-deleted.png)

### 모바일 화면

![모바일 도서 목록](screenshots/08-mobile.png)

## 확인한 것

```powershell
.venv\Scripts\python skeleton/manage.py check
.venv\Scripts\python skeleton/manage.py test books
.venv\Scripts\python skeleton/manage.py makemigrations --check --dry-run
```

서버 테스트 7개를 통과했다. 전체/장르별 조회, 팔로우와 좋아요 토글, 자기 자신 팔로우 차단, 댓글 검증과 작성자 권한, 비로그인 요청, 요청 메서드, CSRF, 쓰레드 작성·수정·삭제를 확인했다.

실제 Chrome에서도 버튼을 눌러 결과를 확인했다. 새로고침 없이 상태가 유지되는지, 새로 추가한 댓글도 바로 삭제되는지, HTML 태그를 댓글로 입력해도 글자로 표시되는지 확인했다. 모바일 너비에서 가로 스크롤이 생기지 않는 것도 확인했다. 위 캡처는 이 과정에서 저장한 화면이다.

## Git 관리 (NF1001)

기존 저장소의 `master`에서 `feat/pjt10-ajax` 브랜치를 만들고 이번 과제 작업을 분리했다. 브랜치 용도는 필수 AJAX 기능 구현과 제출 자료 정리다. 다른 회차 폴더는 수정하지 않았다.

커밋 메시지는 `feat`, `test`, `docs`, `fix`처럼 변경 목적을 앞에 쓰고, 동작을 확인한 단위로 남기는 방식으로 정했다. 이번 작업에서는 필수 기능 구현·검증과 문서 정리를 구분했다. 브랜치를 분리한 뒤 충돌은 발생하지 않았다.

![로컬 Git 작업 내역](screenshots/09-git-history.png)

위 이미지는 실제 로컬 커밋 기록이다. GitLab 업로드와 강사님 Maintainer 등록은 진행하지 않았다. 제출할 때 과제 저장소 이름이 `10-pjt`인지 확인하고, GitLab의 커밋 화면을 직접 캡처해서 추가해야 한다. 로컬 기록 이미지를 GitLab 캡처로 대신 표기하지 않았다.

## 작업하면서 정리한 내용

팔로우와 좋아요는 둘 다 중간 테이블에 관계를 추가하거나 삭제하는 방식이었다. 특히 팔로우는 내가 상대를 팔로우한다고 상대도 나를 팔로우하는 게 아니어서 `symmetrical=False`의 의미를 코드로 확인할 수 있었다.

댓글은 DB에 저장하는 것과 화면에 보여 주는 것이 별개였다. 서버 저장이 성공한 다음 응답에 담긴 댓글 ID로 요소를 만들어야 나중에 같은 댓글을 삭제할 수 있었다. 처음부터 있던 댓글뿐 아니라 새로 추가한 댓글도 삭제할 수 있도록 목록에 클릭 이벤트를 연결했다.

제공 코드의 장르 필터에는 Django의 `truncatechars`를 JavaScript 문자열 안에서 쓰는 부분이 있었다. 템플릿에서 처리되는 값과 브라우저에서 처리되는 값을 구분해야 했다. 응답을 받은 뒤 JavaScript에서 글자 수를 줄이도록 바꿨다.

기능 자체보다 화면과 DB 상태를 맞추는 부분에서 확인할 게 많았다. 버튼 글자만 바꾸면 끝나는 줄 알았는데 개수, 빈 댓글 안내, 중복 클릭까지 같이 봐야 했다. 이번에는 필수 기능이 안정적으로 동작하는 데 집중했다.

## 폴더 구성

- `skeleton/`: Django 소스, fixture, 테스트, 정적 파일
- `screenshots/`: 실제 실행 화면과 로컬 Git 기록
- `live_codes/`: 제공된 참고 코드

Bootstrap 5.3과 Axios는 CDN으로 불러오며, 도서 표지도 외부 URL을 사용한다. 화면을 처음 열 때 인터넷 연결이 필요하다. DB, 가상환경, 업로드 파일, 비밀키 파일은 Git에 포함하지 않는다.
