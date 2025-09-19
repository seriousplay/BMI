const { Sequelize } = require('sequelize');
require('dotenv').config();

let sequelize;

const connectDB = async () => {
  if (sequelize) {
    return sequelize;
  }
  
  try {
    sequelize = new Sequelize(
      process.env.DB_NAME || 'harmoniz',
      process.env.DB_USER || 'harmoniz',
      process.env.DB_PASSWORD || 'harmoniz123',
      {
        host: process.env.DB_HOST || 'localhost',
        dialect: 'postgres',
        port: process.env.DB_PORT || 5432,
        logging: false
      }
    );

    await sequelize.authenticate();
    console.log('数据库连接成功');

    return sequelize;
  } catch (error) {
    console.error('数据库连接失败:', error.message);
    process.exit(1);
  }
};

module.exports = connectDB;