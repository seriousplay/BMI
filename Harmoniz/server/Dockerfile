# 使用阿里云Node.js镜像作为基础镜像
FROM node:latest

# 设置工作目录
WORKDIR /app

# 配置npm使用国内镜像源
RUN npm config set registry https://registry.npmmirror.com

# 复制package.json和package-lock.json
COPY package*.json ./

# 安装依赖
RUN npm install

# 复制应用代码
COPY src/ ./src/

# 暴露端口
EXPOSE 5000

# 设置环境变量
ENV NODE_ENV=development

# 启动应用
CMD ["npm", "run", "dev"]