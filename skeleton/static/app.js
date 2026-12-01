const feedback = document.querySelector('#feedback');
const showError = error => { if (feedback) feedback.textContent = error.response?.data?.error || '요청을 처리하지 못했어요. 잠시 후 다시 시도해 주세요.'; };
const token = () => document.querySelector('[name=csrfmiddlewaretoken]')?.value;
async function post(url, data) { return (await axios.post(url, data, {headers: {'X-CSRFToken': token()}})).data; }
function bindForm(id, action) {
  const form = document.querySelector(id);
  form?.addEventListener('submit', async event => {
    event.preventDefault(); const button = form.querySelector('button'); button.disabled = true;
    if(feedback) feedback.textContent = '';
    try { await action(form); } catch(error) { showError(error); } finally { button.disabled = false; }
  });
}
bindForm('#follow-form', async form => {
  const data = await post(form.action);
  form.querySelector('button').textContent = data.is_followed ? '팔로우 취소' : '팔로우';
  document.querySelector('#followers-count').textContent = data.followers_count;
  document.querySelector('#followings-count').textContent = data.followings_count;
});
bindForm('#like-form', async form => {
  const data = await post(form.action);
  document.querySelector('#like-label').textContent = data.is_liked ? '좋아요 취소' : '좋아요';
  document.querySelector('#likes-count').textContent = data.likes_count;
  form.querySelector('button').setAttribute('aria-pressed', String(data.is_liked));
});
function updateCount(count) { document.querySelector('#comment-count').textContent = count; document.querySelector('#no-comments').hidden = count > 0; }
bindForm('#comment-form', async form => {
  const data = await post(form.action, new FormData(form));
  const row = document.createElement('div'); row.className = 'comment-row'; row.id = `comment-${data.id}`;
  const author = document.createElement('a'); author.href = `/accounts/profile/${encodeURIComponent(data.username)}/`; author.textContent = data.username;
  const content = document.createElement('p'); content.textContent = data.content;
  const button = document.createElement('button'); button.type = 'button'; button.className = 'btn btn-sm btn-outline-secondary delete-comment-btn'; button.dataset.commentId = data.id; button.textContent = '삭제';
  row.append(author, content, button); document.querySelector('#comment-list').append(row); form.reset(); updateCount(data.count);
});
document.querySelector('#comment-list')?.addEventListener('click', async event => {
  const button = event.target.closest('.delete-comment-btn'); if(!button) return;
  button.disabled = true;
  try {
    const list = document.querySelector('#comment-list');
    const data = await post(list.dataset.deleteTemplate.replace('/0/delete/', `/${button.dataset.commentId}/delete/`));
    document.querySelector(`#comment-${button.dataset.commentId}`).remove(); updateCount(data.count);
  } catch(error) { showError(error); button.disabled = false; }
});
let filterRequest = 0;
document.querySelector('#category-filter')?.addEventListener('click', async event => {
  const link = event.target.closest('.category-link'); if(!link) return; event.preventDefault();
  const sequence = ++filterRequest;
  try {
    const response = await axios.get(event.currentTarget.dataset.url, {params: {category: link.dataset.category}});
    if(sequence !== filterRequest) return;
    const list = document.querySelector('#books-list'); list.replaceChildren();
    for (const book of response.data.books) {
      const col = document.createElement('div'); col.className = 'col';
      const card = document.createElement('article'); card.className = 'card book-card h-100';
      const image = document.createElement('img'); image.src = book.cover; image.alt = `${book.title} 표지`;
      const body = document.createElement('div'); body.className = 'card-body';
      const meta = document.createElement('small'); meta.className = 'muted'; meta.textContent = `${book.category__name} · ${book.author}`;
      const title = document.createElement('h2'); title.className = 'card-title mt-2'; title.textContent = book.title;
      const description = document.createElement('p'); description.className = 'card-text'; description.textContent = book.description.length > 140 ? book.description.slice(0, 139) + '…' : book.description;
      const detail = document.createElement('a'); detail.href = `/books/${book.id}/`; detail.className = 'btn btn-success mt-auto'; detail.textContent = '책 살펴보기 →';
      body.append(meta,title,description,detail); card.append(image,body); col.append(card); list.append(col);
    }
    if(!response.data.books.length) list.textContent = '해당 장르의 도서가 없습니다.';
    document.querySelectorAll('.category-link').forEach(item => {item.classList.toggle('active', item === link); item.setAttribute('aria-current', String(item === link));});
    document.querySelector('#book-count').textContent = `${link.dataset.category || '전체'} · ${response.data.books.length}권`;
    feedback.textContent = '';
  } catch(error) { if(sequence === filterRequest) showError(error); }
});
