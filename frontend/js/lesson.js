/**
 * lesson.js
 * 7-Page Textbook Lesson Reader Controller (ByteXL-Inspired Multi-Page Reader)
 * Loads structured 7-page notes, visual comparison diagrams, code labs, and quizzes
 * across Python, ANSI C, Modern C++20, and Enterprise Java 21 (21 topics per course).
 */

import { requireAuth, initLayout } from './common.js?v=20261108_v17';
import { learningPathApi } from './api.js?v=20261108_v17';
import { renderMarkdown } from './utils/markdown.js?v=20261108_v17';
import { showToast } from './components/toast.js?v=20261108_v17';
import { capitalize } from './utils/formatters.js?v=20261108_v17';

const COURSE_LABELS = {
  python: 'Python Systems',
  c: 'ANSI C Systems',
  cpp: 'Modern C++20',
  java: 'Enterprise Java 21',
};

function escapeHtml(str) {
  return String(str || '')
    .replace(/&/g, '&amp;')
    .replace(/</g, '&lt;')
    .replace(/>/g, '&gt;');
}

function renderVisualComparisonHtml(diagram) {
  if (!diagram || !diagram.left || !diagram.right) return '';
  const l = diagram.left;
  const r = diagram.right;

  return `
    <div class="concept-diagram-grid">
      <div class="concept-diagram-card left">
        <div class="diagram-card-head">
          <span class="diagram-card-badge">${escapeHtml(l.badge || 'Conventional')}</span>
          <div class="diagram-card-title">${escapeHtml(l.title)}</div>
          <div class="diagram-card-sub">${escapeHtml(l.subtitle)}</div>
        </div>
        <div class="diagram-flow-row">
          <div class="diagram-flow-node">${escapeHtml(l.input_label)}</div>
          <div class="diagram-flow-arrow">→</div>
          <div class="diagram-flow-node engine">Ad-Hoc Flow</div>
          <div class="diagram-flow-arrow">→</div>
          <div class="diagram-flow-node out">Fragile Output</div>
        </div>
        <div class="diagram-3col-footer">
          <div class="diagram-mini-stat"><strong>What you provide</strong><span>${escapeHtml(l.provide)}</span></div>
          <div class="diagram-mini-stat"><strong>What you get</strong><span>${escapeHtml(l.outcome)}</span></div>
          <div class="diagram-mini-stat"><strong>Works best when</strong><span>${escapeHtml(l.best_when)}</span></div>
        </div>
      </div>

      <div class="concept-diagram-card right">
        <div class="diagram-card-head">
          <span class="diagram-card-badge">${escapeHtml(r.badge || 'Engineering Standard')}</span>
          <div class="diagram-card-title">${escapeHtml(r.title)}</div>
          <div class="diagram-card-sub">${escapeHtml(r.subtitle)}</div>
        </div>
        <div class="diagram-flow-row">
          <div class="diagram-flow-node">${escapeHtml(r.input_label)}</div>
          <div class="diagram-flow-arrow">→</div>
          <div class="diagram-flow-node engine">Systems Engine</div>
          <div class="diagram-flow-arrow">→</div>
          <div class="diagram-flow-node out">Verified Result</div>
        </div>
        <div class="diagram-3col-footer">
          <div class="diagram-mini-stat"><strong>What you provide</strong><span>${escapeHtml(r.provide)}</span></div>
          <div class="diagram-mini-stat"><strong>What you get</strong><span>${escapeHtml(r.outcome)}</span></div>
          <div class="diagram-mini-stat"><strong>Works best when</strong><span>${escapeHtml(r.best_when)}</span></div>
        </div>
      </div>
    </div>
  `;
}

function renderCodeLabsHtml(examples, lang) {
  if (!examples || examples.length === 0) {
    return '<p style="color:#64748B;">No code labs available for this chapter.</p>';
  }
  return examples.map((ex, idx) => `
    <div class="code-demo-card">
      <div class="code-demo-header">
        <span>Lab ${idx + 1} (${escapeHtml(lang.toUpperCase())}): ${escapeHtml(ex.title || 'Code Demonstration')}</span>
        <button type="button" class="btn btn-ghost btn-sm btn-run-playground" data-example-idx="${idx}" style="color:#FDE68A;border-color:rgba(253,230,138,0.3);">
          <span>▶ Open in ${escapeHtml(lang.toUpperCase())} Playground</span>
        </button>
      </div>
      <pre><code>${escapeHtml(ex.code || '')}</code></pre>
      <div class="demo-output-box">
        <div style="font-size:10px;text-transform:uppercase;color:#94A3B8;margin-bottom:4px;letter-spacing:0.06em;">Expected Output</div>
        <div>${escapeHtml(ex.output || ex.expected_output || '')}</div>
      </div>
      ${ex.explanation ? `<div style="padding:10px 18px;background:#1E1308;color:#E2E8F0;font-size:12.5px;border-top:1px solid rgba(255,255,255,0.08);">💡 ${escapeHtml(ex.explanation)}</div>` : ''}
    </div>
  `).join('');
}

function renderQuizzesHtml(quizzes) {
  if (!quizzes || quizzes.length === 0) {
    return '<p style="color:#64748B;">No quiz questions attached to this chapter.</p>';
  }
  return quizzes.map((q, qIdx) => {
    const correctIdx = q.correct_index !== undefined ? q.correct_index : q.correct_answer;
    return `
      <div class="lesson-quiz-container" id="quiz-block-${qIdx}">
        <div style="font-weight:700;font-size:14.5px;color:#0F172A;margin-bottom:12px;">
          Question ${qIdx + 1}: ${escapeHtml(q.question)}
        </div>
        <div class="quiz-options-list">
          ${(q.options || []).map((opt, optIdx) => `
            <button type="button" class="quiz-option-btn" data-qid="${qIdx}" data-oidx="${optIdx}" data-correct="${correctIdx}">
              <span style="width:24px;height:24px;border-radius:50%;background:#E2E8F0;color:#1E293B;display:inline-flex;align-items:center;justify-content:center;font-size:11.5px;font-weight:800;flex-shrink:0;">
                ${String.fromCharCode(65 + optIdx)}
              </span>
              <span>${escapeHtml(opt)}</span>
            </button>
          `).join('')}
        </div>
        <div class="quiz-feedback-box hidden" id="quiz-feedback-${qIdx}" style="margin-top:12px;padding:12px 14px;border-radius:10px;font-size:13px;"></div>
      </div>
    `;
  }).join('');
}

async function init() {
  const user = await requireAuth();
  if (!user) return;

  initLayout('lesson', user);

  // Auto-collapse main navigation sidebar in lesson view for focused textbook reading
  const mainSidebar = document.getElementById('sidebar');
  if (mainSidebar && window.innerWidth > 768) {
    mainSidebar.classList.add('collapsed');
  }

  // Mobile toggle for left chapter outline
  const mobileToggleBtn = document.getElementById('btn-mobile-outline-toggle');
  const outlinePanel = document.getElementById('lesson-outline-panel');
  if (mobileToggleBtn && outlinePanel) {
    mobileToggleBtn.addEventListener('click', () => {
      outlinePanel.classList.toggle('mobile-open');
    });
  }

  const params = new URLSearchParams(window.location.search);
  const courseParam = (params.get('course') || '').toLowerCase();
  let topicId = parseInt(params.get('id') || params.get('topic_id') || '0', 10);
  if (isNaN(topicId) || topicId < 1) {
    if (courseParam === 'c') topicId = 1001;
    else if (courseParam === 'cpp' || courseParam === 'c++') topicId = 2001;
    else if (courseParam === 'java') topicId = 3001;
    else topicId = 1;
  }

  let activePage = Math.min(7, Math.max(1, parseInt(params.get('page') || '1', 10) || 1));

  try {
    const topic = await learningPathApi.getTopicLesson(topicId, courseParam);
    const activeCourse = (topic.course || courseParam || 'python').toLowerCase();
    const courseLabel = COURSE_LABELS[activeCourse] || 'Python Systems';
    const lesson = topic.lesson_content || {};
    const pages = Array.isArray(lesson.pages) && lesson.pages.length > 0 ? lesson.pages : [
      { page_number: 1, short_title: 'Notes', title: topic.name, markdown: lesson.introduction || lesson.explanation || '' },
    ];
    const totalPages = pages.length;
    const examples = lesson.examples || lesson.code_examples || [];
    const quizzes = lesson.quizzes || lesson.practice_questions || [];

    // Back links point directly back to the active course tab
    const backHref = `/learning-path.html?course=${encodeURIComponent(activeCourse)}`;
    const topBack = document.getElementById('topbar-back-course');
    const outlineBack = document.getElementById('outline-back-link');
    const breadcrumbCourse = document.getElementById('breadcrumb-course-link');
    if (topBack) topBack.href = backHref;
    if (outlineBack) outlineBack.href = backHref;
    if (breadcrumbCourse) {
      breadcrumbCourse.href = backHref;
      breadcrumbCourse.textContent = courseLabel;
    }

    // Header & Meta tags
    const setText = (id, val) => { const el = document.getElementById(id); if (el) el.textContent = val; };
    setText('lesson-title', topic.name);
    setText('breadcrumb-topic-name', topic.name);
    setText('lesson-module-tag', `Module ${topic.module_number || 1}: ${topic.module_name || 'Core'}`);
    setText('lesson-diff-tag', capitalize(topic.difficulty || 'beginner'));
    setText('lesson-course-tag', courseLabel);
    setText('lesson-icon', topic.icon || '📖');
    setText('lesson-subtopics', (topic.subtopics || []).slice(0, 4).join(' • '));

    // Left Chapter Outline Sidebar (all topics in course grouped by module)
    const outlineList = document.getElementById('outline-topics-list');
    const outlineMeta = document.getElementById('outline-course-meta');
    const courseTopics = topic.course_topics || [];
    if (outlineMeta) {
      outlineMeta.textContent = `${courseLabel} (${courseTopics.length} Topics)`;
    }
    if (mobileToggleBtn) {
      mobileToggleBtn.querySelector('span').textContent = `📚 Browse ${courseLabel} Topics (${courseTopics.length})`;
    }
    if (outlineList && courseTopics.length > 0) {
      let html = '';
      let lastMod = null;
      courseTopics.forEach((ct) => {
        if (ct.module_number !== lastMod) {
          lastMod = ct.module_number;
          html += `<div class="outline-module-label">Unit ${ct.module_number}: ${escapeHtml(ct.module_name)}</div>`;
        }
        const isCurrent = Number(ct.id) === Number(topic.id);
        html += `
          <a href="/lesson.html?id=${ct.id}&course=${encodeURIComponent(activeCourse)}"
             class="outline-topic-link ${isCurrent ? 'active' : ''}">
            <span>${escapeHtml(ct.name)}</span>
          </a>
        `;
      });
      outlineList.innerHTML = html;
      const activeItem = outlineList.querySelector('.outline-topic-link.active');
      if (activeItem) {
        activeItem.scrollIntoView({ block: 'nearest' });
      }
    }

    // Prev / Next Topic Buttons
    const prevTopicBtn = document.getElementById('btn-prev-topic');
    const nextTopicBtn = document.getElementById('btn-next-topic');
    if (prevTopicBtn && topic.prev_topic) {
      prevTopicBtn.style.display = 'inline-flex';
      prevTopicBtn.title = topic.prev_topic.name;
      prevTopicBtn.onclick = () => {
        window.location.href = `/lesson.html?id=${topic.prev_topic.id}&course=${encodeURIComponent(activeCourse)}`;
      };
    }
    if (nextTopicBtn && topic.next_topic) {
      nextTopicBtn.style.display = 'inline-flex';
      nextTopicBtn.title = topic.next_topic.name;
      nextTopicBtn.onclick = () => {
        window.location.href = `/lesson.html?id=${topic.next_topic.id}&course=${encodeURIComponent(activeCourse)}`;
      };
    }

    // Helper: bind Playground & Quiz interactions inside stage
    function bindStageInteractions(stageEl) {
      stageEl.querySelectorAll('.btn-run-playground').forEach(btn => {
        btn.addEventListener('click', () => {
          const idx = parseInt(btn.getAttribute('data-example-idx'), 10);
          const ex = examples[idx];
          if (ex && ex.code) {
            sessionStorage.setItem('playground_code', ex.code);
            sessionStorage.setItem('playground_lang', activeCourse);
            window.location.href = '/playground.html';
          }
        });
      });

      stageEl.querySelectorAll('.quiz-option-btn').forEach(btn => {
        btn.addEventListener('click', () => {
          const qIdx = parseInt(btn.getAttribute('data-qid'), 10);
          const oIdx = parseInt(btn.getAttribute('data-oidx'), 10);
          const targetCorrect = parseInt(btn.getAttribute('data-correct'), 10);
          const q = quizzes[qIdx] || {};
          const feedEl = stageEl.querySelector(`#quiz-feedback-${qIdx}`);

          btn.parentElement.querySelectorAll('.quiz-option-btn').forEach(b => {
            b.classList.remove('selected', 'correct', 'wrong');
            b.disabled = true;
          });

          if (oIdx === targetCorrect) {
            btn.classList.add('correct');
            if (feedEl) {
              feedEl.style.background = '#ECFDF5';
              feedEl.style.border = '1px solid #A7F3D0';
              feedEl.style.color = '#065F46';
              feedEl.innerHTML = `<strong>✓ Correct!</strong> ${escapeHtml(q.explanation || 'Well done!')}`;
              feedEl.classList.remove('hidden');
            }
          } else {
            btn.classList.add('wrong');
            const correctBtn = btn.parentElement.querySelector(`[data-oidx="${targetCorrect}"]`);
            if (correctBtn) correctBtn.classList.add('correct');
            if (feedEl) {
              feedEl.style.background = '#FEF2F2';
              feedEl.style.border = '1px solid #FECACA';
              feedEl.style.color = '#991B1B';
              feedEl.innerHTML = `<strong>✕ Incorrect.</strong> ${escapeHtml(q.explanation || '')}`;
              feedEl.classList.remove('hidden');
            }
          }
        });
      });
    }

    // Render Page `pageNum` (1..7)
    const stageEl = document.getElementById('lesson-page-stage');
    const stepperEl = document.getElementById('lesson-chapter-nav');
    const prevPageBtn = document.getElementById('btn-prev-page');
    const nextPageBtn = document.getElementById('btn-next-page');
    const bottomCounter = document.getElementById('bottom-page-counter');

    function renderPage(pageNum) {
      activePage = Math.min(totalPages, Math.max(1, pageNum));
      const pObj = pages[activePage - 1] || pages[0];

      if (stepperEl) {
        stepperEl.querySelectorAll('button[data-page]').forEach(b => {
          b.classList.toggle('active', Number(b.getAttribute('data-page')) === activePage);
        });
      }
      if (bottomCounter) {
        bottomCounter.textContent = `Page ${activePage} of ${totalPages}`;
      }
      if (prevPageBtn) {
        prevPageBtn.disabled = activePage <= 1;
        prevPageBtn.style.opacity = activePage <= 1 ? '0.45' : '1';
      }
      if (nextPageBtn) {
        if (activePage < totalPages) {
          nextPageBtn.innerHTML = `Next: Page ${activePage + 1} →`;
          nextPageBtn.onclick = () => renderPage(activePage + 1);
        } else if (topic.next_topic) {
          nextPageBtn.innerHTML = `Next Topic: ${escapeHtml(topic.next_topic.name.slice(0, 24))} ›`;
          nextPageBtn.onclick = () => {
            window.location.href = `/lesson.html?id=${topic.next_topic.id}&course=${encodeURIComponent(activeCourse)}`;
          };
        } else {
          nextPageBtn.innerHTML = '✓ Back to Courses';
          nextPageBtn.onclick = () => { window.location.href = backHref; };
        }
      }

      if (stageEl) {
        let pageHtml = `
          <div class="lesson-page-banner">
            <span class="lesson-page-indicator">PAGE ${activePage} OF ${totalPages} · ${escapeHtml((pObj.short_title || '').toUpperCase())}</span>
            <span style="font-size:12px;color:#64748B;">${escapeHtml(courseLabel)} · Module ${topic.module_number || 1}</span>
          </div>
          <div class="lesson-prose">
            <h2 style="margin-top:4px;border-bottom:2px solid #F1F5F9;padding-bottom:10px;">${escapeHtml(pObj.title || '')}</h2>
            ${renderMarkdown(pObj.markdown || '')}
          </div>
        `;

        if (pObj.visual_diagram) {
          pageHtml += renderVisualComparisonHtml(pObj.visual_diagram);
        }
        if (pObj.examples && pObj.examples.length > 0) {
          pageHtml += renderCodeLabsHtml(pObj.examples, activeCourse);
        }
        if (pObj.quizzes && pObj.quizzes.length > 0) {
          pageHtml += `<div style="margin-top:24px;">${renderQuizzesHtml(pObj.quizzes)}</div>`;
        }

        stageEl.innerHTML = pageHtml;
        bindStageInteractions(stageEl);
        stageEl.scrollIntoView({ behavior: 'smooth', block: 'start' });
      }

      // Sync ?page= param in URL cleanly
      const updatedUrl = `${window.location.pathname}?id=${topic.id}&course=${encodeURIComponent(activeCourse)}&page=${activePage}`;
      window.history.replaceState({}, '', updatedUrl);
    }

    if (stepperEl) {
      stepperEl.querySelectorAll('button[data-page]').forEach(btn => {
        btn.addEventListener('click', () => {
          renderPage(parseInt(btn.getAttribute('data-page'), 10));
        });
      });
    }
    if (prevPageBtn) {
      prevPageBtn.addEventListener('click', () => renderPage(activePage - 1));
    }

    // Initial page render
    renderPage(activePage);

    // Populate Full 7-Page Print Container for complete multi-page PDF export
    const printAllEl = document.getElementById('pdf-print-all-pages');
    if (printAllEl) {
      printAllEl.innerHTML = pages.map((p, idx) => `
        <div class="${idx > 0 ? 'pdf-page-break' : ''}">
          <h2>${escapeHtml(p.title)}</h2>
          ${renderMarkdown(p.markdown || '')}
          ${p.visual_diagram ? renderVisualComparisonHtml(p.visual_diagram) : ''}
          ${p.examples ? renderCodeLabsHtml(p.examples, activeCourse) : ''}
        </div>
      `).join('');
    }

    // PDF & Markdown Downloads (Export ALL 7 Pages)
    const triggerPdfDownload = () => {
      const watermarkUser = document.getElementById('pdf-watermark-user');
      const watermarkDate = document.getElementById('pdf-watermark-date');
      const now = new Date();
      if (watermarkUser) watermarkUser.textContent = `Student: ${user.username || 'Scholar'}`;
      if (watermarkDate) watermarkDate.textContent = `Generated: ${now.toLocaleDateString(undefined, { dateStyle: 'long' })}`;
      showToast('Preparing all 7 pages for PDF export… Select "Save as PDF".', 'info');
      setTimeout(() => window.print(), 250);
    };

    document.getElementById('btn-download-pdf')?.addEventListener('click', triggerPdfDownload);
    document.getElementById('btn-topbar-download-pdf')?.addEventListener('click', triggerPdfDownload);

    document.getElementById('btn-download-markdown')?.addEventListener('click', () => {
      let md = `# PyMentor 7-Page Study Guide — ${topic.name}\n`;
      md += `**Course**: ${courseLabel} | **Module ${topic.module_number || 1}**: ${topic.module_name || ''}\n`;
      md += `**Difficulty**: ${capitalize(topic.difficulty || 'beginner')}\n\n---\n\n`;
      pages.forEach((p) => {
        md += `# ${p.title}\n\n${p.markdown || ''}\n\n`;
        if (p.examples) {
          p.examples.forEach((ex, i) => {
            md += `### Lab ${i + 1}: ${ex.title || ''}\n\`\`\`${activeCourse}\n${ex.code || ''}\n\`\`\`\n\n`;
            if (ex.expected_output) md += `**Expected Output:**\n\`\`\`\n${ex.expected_output}\n\`\`\`\n\n`;
          });
        }
        md += `---\n\n`;
      });
      const blob = new Blob([md], { type: 'text/markdown;charset=utf-8' });
      const url = URL.createObjectURL(blob);
      const a = document.createElement('a');
      a.href = url;
      a.download = `PyMentor_${topic.slug || 'lesson'}_7Pages.md`;
      document.body.appendChild(a);
      a.click();
      document.body.removeChild(a);
      URL.revokeObjectURL(url);
      showToast('Downloaded 7-Page Study Notes (.md)!', 'success');
    });

    // Complete Lesson Handler
    const completeBtn = document.getElementById('btn-complete-lesson');
    if (completeBtn) {
      if (topic.status === 'completed' || topic.lesson_completed) {
        completeBtn.classList.remove('btn-success');
        completeBtn.classList.add('btn-secondary');
        completeBtn.innerHTML = '<span>✓ Lesson Completed</span>';
      }
      completeBtn.addEventListener('click', async () => {
        completeBtn.disabled = true;
        completeBtn.innerHTML = '<span>Saving…</span>';
        try {
          await learningPathApi.completeLesson(topic.id);
          showToast('7-Page Lesson marked complete!', 'success');
          completeBtn.classList.remove('btn-success');
          completeBtn.classList.add('btn-secondary');
          completeBtn.innerHTML = '<span>✓ Lesson Completed</span>';
        } catch (err) {
          showToast(err.message, 'error');
          completeBtn.disabled = false;
          completeBtn.innerHTML = '<span>✓ Mark Lesson Complete</span>';
        }
      });
    }

    const practiceBtn = document.getElementById('btn-practice-topic');
    if (practiceBtn) {
      practiceBtn.href = `/practice.html?course=${encodeURIComponent(activeCourse)}`;
    }
  } catch (err) {
    showToast(`Failed to load topic lesson: ${err.message}`, 'error');
    const stageEl = document.getElementById('lesson-page-stage');
    if (stageEl) {
      stageEl.innerHTML = `<div class="alert alert-error">Could not load lesson: ${escapeHtml(err.message)}</div>`;
    }
  }
}

init();
