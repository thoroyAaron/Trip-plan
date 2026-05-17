import { createApp } from 'vue'
import Antd from 'ant-design-vue'
import 'ant-design-vue/dist/reset.css'
import App from './App.vue'
import router from './router'

// 创建Vue应用实例
const app = createApp(App)
// 注册插件
app.use(router)
app.use(Antd)
// 挂载应用
app.mount('#app')
