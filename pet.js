// ============================================================
// 傲娇黑靴果 · 桌面宠物 — 行为脚本
// ============================================================

const catSvg = document.getElementById('catSvg');
const speechBubble = document.getElementById('speechBubble');
const contextMenu = document.getElementById('contextMenu');
const petContainer = document.getElementById('petContainer');
const zzzGroup = document.getElementById('zzzGroup');

// ===== 状态管理 =====
let currentState = 'idle';
let bubbleTimer = null;
let idleTimer = null;
let timeReminderInterval = null;
let isDragging = false;

// ===== 对话库 =====
const idlePhrases = [
  '哼，才不是在等你',
  '……看我干嘛',
  '离我远点，除非有小鱼干',
  '我只是刚好坐在这里',
  '别以为摸摸头我就会高兴',
  '我不需要关注……好吧偶尔需要',
  '你工作好慢哦',
  '黑靴怎么了，又不耽误走路'
];

const pokedPhrases = [
  '喂！！别碰那里！',
  '喵？！吓我一跳！',
  '你好烦啊（但没走开）',
  '再戳我就走了…好吧不会走',
  '干嘛啦！',
  '……手拿开'
];

const timePhrases = {
  morning:   ['早。今天也要搬砖吗？', '困……你自己加油', '太阳晒屁股了，人类'],
  noon:      ['该吃午饭了，顺便…我也可以', '午饭时间到了，记得给小鱼干'],
  afternoon: ['下午好啊摸鱼人', '困了……我先眯一会儿'],
  evening:   ['晚上了，还不回家？哦你在家', '加班？我陪你…才不是因为关心'],
  night:     ['夜深了，还不睡？', 'ZZZ……（被吵醒）……干嘛？']
};

// ===== Electron 窗口拖拽（兼容处理） =====
// 在 frameless 窗口中使用 -webkit-app-region: drag 原生拖拽
// body = drag region, petContainer = no-drag (可点击)

petContainer.addEventListener('mousedown', (e) => {
  // 用户点击果果本体时开始追踪拖拽意图
  let moved = false;
  const startX = e.clientX;
  const startY = e.clientY;

  const onMove = (ev) => {
    if (Math.abs(ev.clientX - startX) > 3 || Math.abs(ev.clientY - startY) > 3) {
      moved = true;
    }
  };

  const onUp = (ev) => {
    document.removeEventListener('mousemove', onMove);
    document.removeEventListener('mouseup', onUp);

    if (!moved) {
      // 这是点击，不是拖拽
      handleClick(e);
    }
  };

  document.addEventListener('mousemove', onMove);
  document.addEventListener('mouseup', onUp);
});

// ===== 点击交互 =====
function handleClick(e) {
  e.stopPropagation();
  setState('surprised');

  const phrase = pokedPhrases[Math.floor(Math.random() * pokedPhrases.length)];
  showBubble(phrase, 2500);

  setTimeout(() => {
    if (currentState === 'surprised') setState('idle');
  }, 600);
}

// ===== 右键菜单 =====
document.addEventListener('contextmenu', (e) => {
  e.preventDefault();
  contextMenu.style.left = (e.clientX - 10) + 'px';
  contextMenu.style.top = (e.clientY - 10) + 'px';
  contextMenu.classList.add('show');
});

document.addEventListener('click', () => {
  contextMenu.classList.remove('show');
});

contextMenu.addEventListener('click', (e) => {
  e.stopPropagation();
  const action = e.target.dataset.action;
  contextMenu.classList.remove('show');

  switch (action) {
    case 'poke':
      setState('surprised');
      showBubble('喵！！', 1500);
      setTimeout(() => setState('idle'), 600);
      break;
    case 'time':
      remindTime();
      break;
    case 'sleep':
      goToSleep();
      break;
    case 'wake':
      wakeUp();
      break;
    case 'quit':
      showBubble('……哼，要走了吗', 1500);
      setTimeout(() => {
        if (window.electronAPI && window.electronAPI.quit) {
          window.electronAPI.quit();
        } else {
          window.close();
        }
      }, 1200);
      break;
  }
});

// ===== 状态切换 =====
function setState(state) {
  currentState = state;
  const allStates = ['idle', 'happy', 'surprised', 'sleeping', 'walking', 'grooming'];
  catSvg.classList.remove(...allStates.map(s => 'state-' + s));
  catSvg.classList.add('state-' + state);

  if (state === 'sleeping') {
    zzzGroup.classList.add('show');
    const eyelids = catSvg.querySelectorAll('.eye-blink path');
    eyelids.forEach(p => p.setAttribute('opacity', '0.85'));
  } else {
    zzzGroup.classList.remove('show');
    const eyelids = catSvg.querySelectorAll('.eye-blink path');
    eyelids.forEach(p => p.setAttribute('opacity', '0.55'));
  }
}

// ===== 对话气泡 =====
function showBubble(text, duration = 2000) {
  if (bubbleTimer) clearTimeout(bubbleTimer);
  speechBubble.textContent = text;
  speechBubble.classList.add('show');

  bubbleTimer = setTimeout(() => {
    speechBubble.classList.remove('show');
    bubbleTimer = null;
  }, duration);
}

// ===== 时间提醒 =====
function remindTime() {
  const now = new Date();
  const h = now.getHours();
  const m = now.getMinutes();
  const timeStr = `${h}:${String(m).padStart(2, '0')}`;

  let category;
  if (h >= 6 && h < 10) category = 'morning';
  else if (h >= 10 && h < 12) category = 'noon';
  else if (h >= 12 && h < 17) category = 'afternoon';
  else if (h >= 17 && h < 21) category = 'evening';
  else category = 'night';

  const phrase = timePhrases[category][Math.floor(Math.random() * timePhrases[category].length)];

  setState('happy');
  showBubble(`🕐 ${timeStr} — ${phrase}`, 4000);
  setTimeout(() => setState('idle'), 800);
}

// 整点提醒
function setupTimeReminder() {
  const now = new Date();
  const nextHour = new Date(now);
  nextHour.setHours(now.getHours() + 1, 0, 0, 0);

  setTimeout(() => {
    remindTime();
    timeReminderInterval = setInterval(remindTime, 3600000);
  }, nextHour - now);
}

// ===== 睡眠/唤醒 =====
function goToSleep() {
  if (currentState === 'sleeping') return;
  setState('sleeping');
  showBubble('Zzz……zzz……', 3000);
}

function wakeUp() {
  if (currentState !== 'sleeping') return;
  setState('surprised');
  showBubble('……嗯？天亮了吗？', 2500);
  setTimeout(() => setState('idle'), 700);
}

// ===== 闲时随机行为 =====
function randomIdleBehavior() {
  if (currentState === 'sleeping' || currentState === 'surprised') return;

  const rand = Math.random();

  if (rand < 0.2) {
    const phrase = idlePhrases[Math.floor(Math.random() * idlePhrases.length)];
    showBubble(phrase, 3000);
  } else if (rand < 0.25) {
    setState('happy');
    showBubble('（伸懒腰）', 2000);
    setTimeout(() => setState('idle'), 1500);
  } else if (rand < 0.28) {
    goToSleep();
    const sleepDuration = 30000 + Math.random() * 90000;
    setTimeout(() => { if (currentState === 'sleeping') wakeUp(); }, sleepDuration);
  }

  idleTimer = setTimeout(randomIdleBehavior, 30000 + Math.random() * 150000);
}

// ===== 鼠标悬停 =====
petContainer.addEventListener('mouseenter', () => {
  if (currentState === 'idle') setState('happy');
});

petContainer.addEventListener('mouseleave', () => {
  if (currentState === 'happy' && !speechBubble.classList.contains('show')) {
    setState('idle');
  }
});

// ===== 初始化 =====
function init() {
  setState('idle');
  idleTimer = setTimeout(randomIdleBehavior, 15000 + Math.random() * 30000);
  setupTimeReminder();

  setTimeout(() => showBubble('哼，我才不是桌面宠物', 3000), 2000);
  console.log('🐾 傲娇黑靴果 已就位');
}

init();

window.addEventListener('beforeunload', () => {
  if (idleTimer) clearTimeout(idleTimer);
  if (bubbleTimer) clearTimeout(bubbleTimer);
  if (timeReminderInterval) clearInterval(timeReminderInterval);
});
