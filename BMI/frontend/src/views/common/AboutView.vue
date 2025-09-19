<template>
  <div class="about-view">
    <div class="container">
      <h1>关于北冥智学</h1>
      <div class="content">
        <section class="mission">
          <h2>我们的使命</h2>
          <p>北冥智学致力于通过AI技术实现K12教育的个性化和智能化，让每个学生都能在适合自己的学习路径上茁壮成长。</p>
        </section>
        
        <section class="vision">
          <h2>我们的愿景</h2>
          <p>让每个孩子在AI赋能下，实现从鲲到鹏的蜕变。</p>
        </section>
        
        <section class="values">
          <h2>核心价值观</h2>
          <ul>
            <li>个性化学习：因材施教，尊重每个学生的独特性</li>
            <li>技术创新：持续探索AI在教育领域的应用</li>
            <li>教育质量：始终以提高学习效果为核心目标</li>
            <li>开放合作：与学校、教师、家长共同构建教育生态</li>
          </ul>
        </section>
      </div>
    </div>
  </div>
</template>

<script setup lang="ts">
import { onMounted } from 'vue'

onMounted(() => {
  console.log('About view mounted')
})
</script>

<style scoped>
.about-view {
  min-height: 100vh;
  padding: 2rem;
  background: #f8f9fa;
}

.container {
  max-width: 800px;
  margin: 0 auto;
}

h1 {
  text-align: center;
  color: #333;
  margin-bottom: 2rem;
}

.content section {
  margin-bottom: 2rem;
  padding: 1.5rem;
  background: white;
  border-radius: 8px;
  box-shadow: 0 2px 4px rgba(0, 0, 0, 0.1);
}

section h2 {
  color: #667eea;
  margin-bottom: 1rem;
}

section p {
  line-height: 1.6;
  color: #666;
}

section ul {
  list-style: none;
  padding: 0;
}

section li {
  padding: 0.5rem 0;
  color: #666;
  border-left: 3px solid #667eea;
  padding-left: 1rem;
  margin-bottom: 0.5rem;
}
</style>