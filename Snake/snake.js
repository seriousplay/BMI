// 获取DOM元素
const canvas = document.getElementById('gameCanvas');
const ctx = canvas.getContext('2d');
const scoreElement = document.getElementById('score');
const highScoreElement = document.getElementById('high-score');
const startBtn = document.getElementById('startBtn');
const pauseBtn = document.getElementById('pauseBtn');
const resetBtn = document.getElementById('resetBtn');
const dirButtons = document.querySelectorAll('.dir-btn');

// 创建游戏结束弹窗
const modal = document.createElement('div');
modal.className = 'modal';
modal.innerHTML = `
    <div class="modal-content">
        <h2>游戏结束!</h2>
        <p>你的得分: <span id="final-score">0</span></p>
        <button id="play-again-btn">再玩一次</button>
    </div>
`;
document.body.appendChild(modal);
const finalScoreElement = document.getElementById('final-score');
const playAgainBtn = document.getElementById('play-again-btn');
const modalContent = document.querySelector('.modal-content');

// 游戏设置
const gridSize = 20;
const tileCount = canvas.width / gridSize;

// 游戏变量
let snake = [];
let food = {};
let score = 0;
let highScore = localStorage.getItem('snakeHighScore') || 0;
let dx = gridSize; // 初始方向：右
let dy = 0;
let gameLoopId = null;
let isPaused = false;
let isGameOver = false;

// 更新最高分显示
highScoreElement.textContent = highScore;

// 初始化蛇
function initSnake() {
    snake = [
        { x: 10 * gridSize, y: 10 * gridSize },
        { x: 9 * gridSize, y: 10 * gridSize },
        { x: 8 * gridSize, y: 10 * gridSize }
    ];
}

// 生成食物
function generateFood() {
    // 确保食物不会生成在蛇身上
    let newFood;
    do {
        newFood = {
            x: Math.floor(Math.random() * tileCount) * gridSize,
            y: Math.floor(Math.random() * tileCount) * gridSize
        };
    } while (snake.some(segment => segment.x === newFood.x && segment.y === newFood.y));

    food = newFood;
}

// 绘制蛇
function drawSnake() {
    snake.forEach((segment, index) => {
        // 头部样式
        if (index === 0) {
            ctx.fillStyle = '#4CAF50';
            ctx.shadowBlur = 10;
            ctx.shadowColor = 'rgba(0, 0, 0, 0.2)';
        } else {
            // 身体渐变效果
            const alpha = 1 - (index / snake.length * 0.5);
            ctx.fillStyle = `rgba(76, 175, 80, ${alpha})`;
            ctx.shadowBlur = 0;
        }

        ctx.fillRect(segment.x, segment.y, gridSize, gridSize);

        // 边框
        ctx.strokeStyle = '#fff';
        ctx.lineWidth = 2;
        ctx.strokeRect(segment.x, segment.y, gridSize, gridSize);
    });
}

// 绘制食物
function drawFood() {
    ctx.fillStyle = '#f44336';
    ctx.shadowBlur = 10;
    ctx.shadowColor = 'rgba(244, 67, 54, 0.5)';
    ctx.beginPath();
    ctx.arc(food.x + gridSize / 2, food.y + gridSize / 2, gridSize / 2, 0, Math.PI * 2);
    ctx.fill();
    ctx.shadowBlur = 0;
}

// 移动蛇
function moveSnake() {
    const head = {
        x: snake[0].x + dx,
        y: snake[0].y + dy
    };

    // 检查是否撞墙
    if (
        head.x < 0 ||
        head.x >= canvas.width ||
        head.y < 0 ||
        head.y >= canvas.height
    ) {
        gameOver();
        return;
    }

    // 添加新头部
    snake.unshift(head);

    // 检查是否撞到自己（排除头部本身）
    if (snake.slice(1).some(segment => segment.x === head.x && segment.y === head.y)) {
        gameOver();
        return;
    }

    // 检查是否吃到食物
    if (head.x === food.x && head.y === food.y) {
        score += 10;
        scoreElement.textContent = score;
        generateFood();

        // 分数闪烁效果
        scoreElement.classList.add('flash');
        setTimeout(() => scoreElement.classList.remove('flash'), 500);
    } else {
        // 移除尾部
        snake.pop();
    }
}

// 绘制游戏
function draw() {
    // 清空画布
    ctx.clearRect(0, 0, canvas.width, canvas.height);

    // 绘制网格
    ctx.strokeStyle = '#eee';
    ctx.lineWidth = 1;
    for (let i = 0; i <= tileCount; i++) {
        // 水平线
        ctx.beginPath();
        ctx.moveTo(0, i * gridSize);
        ctx.lineTo(canvas.width, i * gridSize);
        ctx.stroke();

        // 垂直线
        ctx.beginPath();
        ctx.moveTo(i * gridSize, 0);
        ctx.lineTo(i * gridSize, canvas.height);
        ctx.stroke();
    }

    drawFood();
    drawSnake();
}

// 游戏循环
function gameLoop() {
    if (!isPaused && !isGameOver) {
        moveSnake();
        draw();
    }
    gameLoopId = requestAnimationFrame(gameLoop);
}

// 游戏结束
function gameOver() {
    isGameOver = true;
    cancelAnimationFrame(gameLoopId);

    // 更新最高分
    if (score > highScore) {
        highScore = score;
        localStorage.setItem('snakeHighScore', highScore);
        highScoreElement.textContent = highScore;
    }

    // 显示游戏结束弹窗
    finalScoreElement.textContent = score;
    modal.style.display = 'flex';

    // 弹窗动画
    modalContent.style.transform = 'scale(0.8)';
    modalContent.style.opacity = '0';
    setTimeout(() => {
        modalContent.style.transition = 'transform 0.3s ease, opacity 0.3s ease';
        modalContent.style.transform = 'scale(1)';
        modalContent.style.opacity = '1';
    }, 10);
}

// 开始游戏
function startGame() {
    if (isGameOver) {
        resetGame();
    }

    if (gameLoopId) {
        cancelAnimationFrame(gameLoopId);
    }

    isPaused = false;
    isGameOver = false;
    gameLoop();

    // 更新按钮状态
    startBtn.disabled = true;
    pauseBtn.disabled = false;
}

// 暂停游戏
function pauseGame() {
    isPaused = !isPaused;
    pauseBtn.textContent = isPaused ? '继续' : '暂停';
}

// 重置游戏
function resetGame() {
    // 取消当前游戏循环
    if (gameLoopId) {
        cancelAnimationFrame(gameLoopId);
    }

    // 重置游戏变量
    score = 0;
    scoreElement.textContent = score;
    dx = gridSize;
    dy = 0;
    isPaused = false;
    isGameOver = false;
    modal.style.display = 'none';

    // 重新初始化
    initSnake();
    generateFood();
    draw();

    // 更新按钮状态
    startBtn.disabled = false;
    pauseBtn.disabled = true;
    pauseBtn.textContent = '暂停';
}

// 处理键盘控制
function handleKeyDown(e) {
    const key = e.key;

    // 防止蛇反向移动
    if ((key === 'ArrowUp' || key === 'w') && dy !== gridSize) {
        dx = 0;
        dy = -gridSize;
    } else if ((key === 'ArrowDown' || key === 's') && dy !== -gridSize) {
        dx = 0;
        dy = gridSize;
    } else if ((key === 'ArrowLeft' || key === 'a') && dx !== gridSize) {
        dx = -gridSize;
        dy = 0;
    } else if ((key === 'ArrowRight' || key === 'd') && dx !== -gridSize) {
        dx = gridSize;
        dy = 0;
    } else if (key === ' ') {
        // 空格键暂停/继续
        if (!isGameOver) {
            pauseGame();
        }
    }
}

// 处理移动端按钮控制
function handleDirButtonClick(e) {
    const direction = e.target.getAttribute('data-direction');

    if (direction === 'up' && dy !== gridSize) {
        dx = 0;
        dy = -gridSize;
    } else if (direction === 'down' && dy !== -gridSize) {
        dx = 0;
        dy = gridSize;
    } else if (direction === 'left' && dx !== gridSize) {
        dx = -gridSize;
        dy = 0;
    } else if (direction === 'right' && dx !== -gridSize) {
        dx = gridSize;
        dy = 0;
    }
}

// 事件监听器
startBtn.addEventListener('click', startGame);
pauseBtn.addEventListener('click', pauseGame);
resetBtn.addEventListener('click', resetGame);
playAgainBtn.addEventListener('click', resetGame);
window.addEventListener('keydown', handleKeyDown);
dirButtons.forEach(button => button.addEventListener('click', handleDirButtonClick));

// 初始化游戏
initSnake();
generateFood();
draw();

// 禁用暂停按钮初始状态
pauseBtn.disabled = true;