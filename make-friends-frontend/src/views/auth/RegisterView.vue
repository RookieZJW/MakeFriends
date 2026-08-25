<template>
  <div class="register-page">
    <!-- 装饰性浮动圆形 -->
    <div class="blob blob-1"></div>
    <div class="blob blob-2"></div>
    <div class="blob blob-3"></div>
    <div class="blob blob-4"></div>

    <!-- 注册卡片 -->
    <div class="register-card">
      <div class="brand">
        <div class="brand-logo">♡</div>
        <h1 class="brand-title gradient-text">加入Meeture</h1>
        <p class="brand-sub">创建账号，开启你的校园Meeture之旅</p>
      </div>

      <el-form ref="formRef" :model="form" :rules="rules" size="large" label-position="top">
        <el-form-item prop="phone" label="手机号">
          <el-input v-model="form.phone" placeholder="请输入手机号" :prefix-icon="Iphone" maxlength="11" />
        </el-form-item>

        <el-form-item prop="nickname" label="昵称">
          <el-input v-model="form.nickname" placeholder="给自己起个昵称" :prefix-icon="User" maxlength="20" />
        </el-form-item>

        <el-form-item prop="gender" label="性别">
          <el-radio-group v-model="form.gender" class="gender-group">
            <el-radio :value="2">
              <span class="gender-opt female">♀ 小仙女</span>
            </el-radio>
            <el-radio :value="1">
              <span class="gender-opt male">♂ 小哥哥</span>
            </el-radio>
          </el-radio-group>
        </el-form-item>

        <el-form-item prop="password" label="密码">
          <el-input
            v-model="form.password"
            :type="showPwd ? 'text' : 'password'"
            placeholder="6-20位密码"
            :prefix-icon="Lock"
          >
            <template #suffix>
              <el-icon class="pwd-toggle" @click="showPwd = !showPwd">
                <View v-if="showPwd" />
                <Hide v-else />
              </el-icon>
            </template>
          </el-input>
        </el-form-item>

        <el-form-item prop="confirmPassword" label="确认密码">
          <el-input
            v-model="form.confirmPassword"
            :type="showPwd2 ? 'text' : 'password'"
            placeholder="请再次输入密码"
            :prefix-icon="Lock"
          >
            <template #suffix>
              <el-icon class="pwd-toggle" @click="showPwd2 = !showPwd2">
                <View v-if="showPwd2" />
                <Hide v-else />
              </el-icon>
            </template>
          </el-input>
        </el-form-item>

        <el-form-item prop="agree">
          <el-checkbox v-model="form.agree">
            我已阅读并同意 <a class="protocol" @click="openUserAgreement">《用户协议》</a> 和 <a class="protocol" @click="openPrivacyPolicy">《隐私政策》</a>
          </el-checkbox>
        </el-form-item>

        <button class="register-btn" :class="{ loading }" @click="onRegister" :disabled="loading">
          <span v-if="!loading">注 册</span>
          <span v-else class="loader"></span>
        </button>
      </el-form>

      <div class="bottom-link">
        已有账号？<router-link to="/login" class="link">去登录 →</router-link>
      </div>
    </div>

    <p class="copyright">© 2026 Meeture · Meet your future</p>

    <!-- 用户协议弹窗 -->
    <Teleport to="body">
      <el-dialog
        v-model="userAgreementVisible"
        title=""
        width="min(720px, 94vw)"
        :close-on-click-modal="false"
        destroy-on-close
        align-center
        class="protocol-dialog"
      >
        <template #header="{ close }">
          <div class="proto-header">
            <div class="proto-title">📜 《用户协议》</div>
            <button class="proto-close" @click="close">×</button>
          </div>
        </template>
        <div class="proto-body">
          <div class="proto-updated">最后更新：2026 年 8 月 19 日</div>

          <h3 class="proto-h3">一、总则</h3>
          <p class="proto-p">欢迎使用「Meeture」未来相遇平台（以下简称「Meeture」或「本平台」）。本协议是您与Meeture 运营团队之间，就您使用本平台服务等相关事宜所签订的协议。请您在使用本平台服务前，仔细阅读本协议的全部内容，特别是以<strong>粗体下划线</strong>标识的条款。</p>
          <p class="proto-p"><strong><u>您注册并使用本平台，即视为您已阅读、理解并同意本协议的全部内容。</u></strong>如您不同意本协议任何内容，请停止注册并不要使用本平台服务。</p>

          <h3 class="proto-h3">二、服务说明</h3>
          <p class="proto-p">2.1 Meeture 致力于为在校大学生及青年群体提供一个健康、友善、真实的校园社交环境，帮助用户结识志同道合的学习Meeture、运动Meeture、生活Meeture、旅行Meeture等。</p>
          <p class="proto-p">2.2 本平台服务包括但不限于：用户注册与资料展示、推荐与搜索、即时消息聊天、动态发布与互动、AI 灵魂匹配等功能。</p>
          <p class="proto-p">2.3 Meeture 保留随时变更、中断或终止部分或全部服务的权利，届时将通过站内信或公告方式通知您。</p>

          <h3 class="proto-h3">三、账号注册与安全</h3>
          <p class="proto-p">3.1 您在注册时应提供真实、准确、完整的个人信息（手机号、昵称、性别等），并对账号下的所有行为承担责任。</p>
          <p class="proto-p">3.2 <strong><u>您应妥善保管账号和密码，因您本人原因导致账号被盗或信息泄露，相关责任由您自行承担。</u></strong>发现异常请立即联系客服。</p>
          <p class="proto-p">3.3 您承诺不得以虚假信息、冒用他人身份、购买手机号等不正当方式注册账号，Meeture 有权封禁此类账号并追究责任。</p>
          <p class="proto-p">3.4 每个手机号仅可注册一个Meeture账号，账号仅限本人使用，禁止出借、赠与、买卖或共享。</p>

          <h3 class="proto-h3">四、用户行为规范</h3>
          <p class="proto-p">4.1 您承诺在使用本平台服务时遵守中华人民共和国法律法规，不得利用本平台从事任何违法违规活动，包括但不限于：</p>
          <ul class="proto-ul">
            <li>发布、传播违法违规、涉黄涉暴、政治敏感、诈骗、传销、赌博等内容；</li>
            <li>发布虚假信息、冒充他人身份、恶意造谣诽谤、攻击辱骂他人；</li>
            <li>频繁骚扰他人、发送商业广告或与社交无关的垃圾消息；</li>
            <li>使用外挂、脚本、爬虫、自动化工具等异常方式注册、登录、访问或刷取互动数据；</li>
            <li>侵犯他人肖像权、隐私权、著作权、名誉权等合法权益。</li>
          </ul>
          <p class="proto-p">4.2 <strong><u>如您违反上述行为规范，Meeture 有权根据情节轻重采取警告、限流、禁言、冻结账号、永久封禁等措施，涉嫌违法的将依法移送公安机关。</u></strong></p>
          <p class="proto-p">4.3 请您文明交友、互相尊重，拒绝一切不礼貌、不道德的语言和行为，共同营造温暖友善的社交氛围。</p>

          <h3 class="proto-h3">五、内容知识产权</h3>
          <p class="proto-p">5.1 您在Meeture 平台上发布的文字、图片、视频等原创内容，其知识产权归您本人所有。同时，您授予Meeture免费的、非排他的、可再许可的使用权，用于平台展示、推荐、传播及服务优化等目的。</p>
          <p class="proto-p">5.2 Meeture 平台的软件、界面设计、UI 元素、文案、商标、算法等均受相关法律保护，未经授权您不得复制、修改、分发或商业使用。</p>

          <h3 class="proto-h3">六、免责声明</h3>
          <p class="proto-p">6.1 <strong><u>Meeture 平台仅提供用户间的社交信息展示与沟通工具，不参与用户线下见面、约会、交易等实际行为，因此类行为导致的任何人身、财产损失由您自行承担，建议您在公共场合见面并做好自我保护。</u></strong></p>
          <p class="proto-p">6.2 因不可抗力（自然灾害、网络故障、电力中断、系统维护、黑客攻击等）导致服务中断或数据丢失，Meeture 不承担责任，但会尽力恢复服务。</p>
          <p class="proto-p">6.3 AI 灵魂匹配功能的结果由大模型基于算法生成，仅供娱乐和参考，不构成任何交友建议或承诺，请理性看待。</p>

          <h3 class="proto-h3">七、服务变更、中断与终止</h3>
          <p class="proto-p">7.1 Meeture 有权根据业务需要，对平台功能进行调整、升级、下线，将尽量提前公告。</p>
          <p class="proto-p">7.2 如您希望注销账号，可通过「我的 → 设置 → 注销账号」通道提交申请，Meeture 将在核实您的身份后依法删除或匿名化处理您的个人信息。</p>

          <h3 class="proto-h3">八、协议的修改</h3>
          <p class="proto-p">8.1 Meeture 有权根据法律法规及业务运营需要不定期修改本协议，修改后的协议将在平台内公告。<strong><u>如您在协议修改后继续使用本平台服务，即视为您同意修改后的协议。</u></strong></p>

          <h3 class="proto-h3">九、联系我们</h3>
          <p class="proto-p">如您对本协议或平台服务有任何疑问、投诉或建议，欢迎通过以下方式联系我们：</p>
          <ul class="proto-ul">
            <li>📮 邮箱：support@daban.app</li>
            <li>💬 APP 内「帮助与反馈」通道</li>
            <li>📍 办公地址：北京市海淀区中关村东路 1 号院</li>
          </ul>

          <div class="proto-bottom-tip">再次感谢您选择 Meeture，愿你在 Meeture 的每一次相遇，都是未来的开始 ✨</div>
        </div>
      </el-dialog>
    </Teleport>

    <!-- 隐私政策弹窗 -->
    <Teleport to="body">
      <el-dialog
        v-model="privacyPolicyVisible"
        title=""
        width="min(720px, 94vw)"
        :close-on-click-modal="false"
        destroy-on-close
        align-center
        class="protocol-dialog"
      >
        <template #header="{ close }">
          <div class="proto-header">
            <div class="proto-title">🔒 《隐私政策》</div>
            <button class="proto-close" @click="close">×</button>
          </div>
        </template>
        <div class="proto-body">
          <div class="proto-updated">最后更新：2026 年 8 月 19 日</div>

          <div class="proto-important-box">
            <strong>引言：</strong>Meeture 深知个人信息对您的重要性，我们承诺将严格按照法律法规要求，采取相应的安全保护措施，尽力保护您的个人信息安全可控。请您在使用我们的服务前，仔细阅读并充分理解本《隐私政策》，尤其是<u>标粗下划线</u>的重要条款。
          </div>

          <h3 class="proto-h3">一、我们收集的信息</h3>
          <p class="proto-p">为了向您提供核心功能、保障账号安全、优化平台体验，我们可能会收集以下类型的信息：</p>
          <p class="proto-p"><strong>1.1 注册必填信息：</strong>手机号、密码（加密存储）、昵称、性别。<strong><u>这是您使用Meeture必须提供的基本信息，若不提供则无法完成注册和登录。</u></strong></p>
          <p class="proto-p"><strong>1.2 完善资料信息（您自愿填写）：</strong>头像、生日、年龄、身高、体重、所在城市、职业、兴趣爱好、个性签名等。您可以在注册后选择跳过或在「编辑资料」中随时补充和修改。</p>
          <p class="proto-p"><strong>1.3 自动收集的设备与日志信息：</strong>设备型号、操作系统版本、IP 地址、访问时间、浏览器/客户端特征、请求日志、崩溃日志等。此类信息用于账号风控、反作弊、服务稳定性优化。</p>
          <p class="proto-p"><strong>1.4 您主动发布与互动的信息：</strong>您发布的动态（文字、图片）、发送的聊天消息、点赞、评论、关注、收藏、匹配记录等。<strong><u>请注意：聊天消息仅通信双方可见，Meeture不会将您的聊天内容用于与核心服务无关的目的。</u></strong></p>
          <p class="proto-p"><strong>1.5 位置信息（您可随时拒绝）：</strong>如您授权位置权限，我们会在推荐同城Meeture时使用您的大致城市级定位信息，或读取您手动填写的城市。拒绝授权不影响基础功能使用。</p>

          <h3 class="proto-h3">二、我们如何使用信息</h3>
          <p class="proto-p">2.1 完成注册、登录、身份核验、密码找回等账号管理功能；</p>
          <p class="proto-p">2.2 为您展示个人资料、推荐Meeture、搜索用户、匹配好友；</p>
          <p class="proto-p">2.3 实现即时通讯、动态发布与互动等社交功能；</p>
          <p class="proto-p">2.4 提供 AI 灵魂匹配等增值服务（使用您公开的资料字段进行匹配分析，<strong><u>结果仅您本人可见</u></strong>，且不会对外披露）；</p>
          <p class="proto-p">2.5 账号风控：识别与防范注册刷号、恶意骚扰、诈骗、爬虫等异常行为，维护平台安全；</p>
          <p class="proto-p">2.6 平台功能优化、故障排查、用户体验分析（去标识化后的数据）；</p>
          <p class="proto-p">2.7 向您推送系统通知、活动提醒（可在「设置-通知」中关闭）；</p>
          <p class="proto-p">2.8 遵守法律法规要求或配合有权机关的合法协查。</p>

          <h3 class="proto-h3">三、信息的共享、转让与公开披露</h3>
          <p class="proto-p"><strong><u>原则：未经您的单独同意，Meeture不会向任何第三方共享、转让或公开披露您的个人信息，以下情形除外：</u></strong></p>
          <ul class="proto-ul">
            <li>3.1 经过匿名化/去标识化处理后，用于统计分析、产品研究的共享（无法识别到您本人）；</li>
            <li>3.2 与受严格保密约束的第三方服务商共享（如：云服务提供商、短信服务商、图片存储服务商），且共享范围仅限完成服务所必需的最少信息；</li>
            <li>3.3 基于法律法规、司法机关、行政机关的合法要求，在必要范围内提供；</li>
            <li>3.4 为保护Meeture、用户或公众的人身财产安全，在紧急情况下所必需时。</li>
          </ul>
          <p class="proto-p"><strong>3.5 重要提示：</strong>您的头像、昵称、性别、生日、年龄、身高、体重、城市、职业、兴趣爱好、个性签名等「公开资料」会被其他Meeture用户在浏览主页、推荐列表时看到，请您谨慎填写敏感信息。如您希望隐藏部分字段，可随时在「编辑资料」中修改或删除。</p>

          <h3 class="proto-h3">四、我们如何存储和保护信息</h3>
          <p class="proto-p">4.1 <strong>存储地域：</strong>您的个人信息全部存储于中华人民共和国境内的服务器，不会跨境传输。</p>
          <p class="proto-p">4.2 <strong>存储期限：</strong>我们仅在实现目的所必需的最短期限内保留您的信息。账号注销后，我们将依据法律要求在法定期限届满后删除或匿名化处理您的信息（法律法规另有要求的除外）。</p>
          <p class="proto-p">4.3 <strong>安全措施：</strong>我们采用 HTTPS 加密传输、密码散列加盐存储（不可逆）、数据分级权限、访问审计、数据库加密、漏洞扫描、网络防火墙、入侵检测等行业成熟的安全措施保护您的信息。</p>
          <p class="proto-p">4.4 <strong><u>尽管我们会尽力保障安全，但请您理解：互联网环境并非 100% 安全，请您妥善保管自己的账号密码、不要在公共设备上自动保存登录态、警惕钓鱼链接。</u></strong></p>

          <h3 class="proto-h3">五、您对个人信息的权利</h3>
          <p class="proto-p">根据相关法律法规，您对您的个人信息享有以下权利，您可通过 APP 内的对应功能或联系我们的方式行使：</p>
          <ul class="proto-ul">
            <li>✅ <strong>访问权：</strong>随时查看您的个人资料、动态、聊天记录；</li>
            <li>✅ <strong>更正/补充权：</strong>在「编辑资料」中随时修改或补充您的信息；</li>
            <li>✅ <strong>删除权：</strong>可删除您的单条动态、清空聊天记录、撤回部分资料字段；</li>
            <li>✅ <strong>撤回同意：</strong>您可随时撤回此前给予的位置、通知、相册等权限授权（通过系统设置）；</li>
            <li>✅ <strong>账号注销权：</strong>在「我的 → 设置 → 注销账号」提交申请，经核验身份后 15 个工作日内完成处理，注销后您的信息将按本政策 4.2 条处理；</li>
            <li>✅ <strong>投诉与申诉权：</strong>如您认为我们的信息处理行为侵害了您的合法权益，可联系客服提出投诉。</li>
          </ul>

          <h3 class="proto-h3">六、未成年人保护</h3>
          <p class="proto-p"><strong><u>Meeture是为在校大学生及青年群体（建议 18 周岁以上）提供的社交平台。若您未满 18 周岁，请在监护人陪同下阅读本政策并在征得监护人同意后使用本平台。</u></strong>我们会尽力识别并限制未成年人账号，如发现冒用成年人身份注册，我们有权采取限制措施。</p>

          <h3 class="proto-h3">七、Cookie 与同类技术</h3>
          <p class="proto-p">7.1 为向您提供更顺畅的访问体验，我们会在您的设备上存储少量 Cookie 或本地存储数据（如登录态、主题偏好），您可通过浏览器或设备设置随时清除。</p>
          <p class="proto-p">7.2 清除 Cookie 可能导致您需要重新登录或部分功能体验受限。</p>

          <h3 class="proto-h3">八、政策的更新</h3>
          <p class="proto-p">8.1 我们可能会适时对本《隐私政策》进行修订，修订版本会及时在本页面发布并标注「最后更新日期」。<strong><u>若在修订后您继续使用我们的服务，即视为您同意修订后的内容。</u></strong></p>

          <h3 class="proto-h3">九、联系我们</h3>
          <p class="proto-p">如果您对本政策有任何疑问、意见或建议，或希望行使您的个人信息权利，欢迎通过以下方式与我们联系：</p>
          <ul class="proto-ul">
            <li>📮 邮箱：privacy@daban.app</li>
            <li>💬 APP 内「我的 → 设置 → 帮助与反馈 → 隐私问题」</li>
            <li>⏱️ 响应时效：一般在 15 个工作日内响应处理</li>
          </ul>

          <div class="proto-bottom-tip">Meeture始终将您的隐私放在第一位。感谢您的信任，我们会持续守护您的数据安全 💙</div>
        </div>
      </el-dialog>
    </Teleport>
  </div>
</template>

<script setup>
import { ref, reactive } from 'vue'
import { useRouter } from 'vue-router'
import { Iphone, Lock, View, Hide, User } from '@element-plus/icons-vue'
import { ElMessage } from 'element-plus'
import { register } from '@/api/auth'

// -------- 协议弹窗 --------
const userAgreementVisible = ref(false)
const privacyPolicyVisible = ref(false)
function openUserAgreement(e) {
  if (e) { e.preventDefault(); e.stopPropagation() }
  userAgreementVisible.value = true
}
function openPrivacyPolicy(e) {
  if (e) { e.preventDefault(); e.stopPropagation() }
  privacyPolicyVisible.value = true
}

const router = useRouter()
const formRef = ref(null)
const showPwd = ref(false)
const showPwd2 = ref(false)
const loading = ref(false)

const form = reactive({
  phone: '',
  nickname: '',
  gender: 2,
  password: '',
  confirmPassword: '',
  agree: false
})

const validateConfirm = (rule, value, callback) => {
  if (value !== form.password) {
    callback(new Error('两次输入的密码不一致'))
  } else {
    callback()
  }
}

const validateAgree = (rule, value, callback) => {
  if (!value) {
    callback(new Error('请先同意用户协议'))
  } else {
    callback()
  }
}

const rules = {
  phone: [
    { required: true, message: '请输入手机号', trigger: 'blur' },
    { pattern: /^1[3-9]\d{9}$/, message: '手机号格式不正确', trigger: 'blur' }
  ],
  nickname: [
    { required: true, message: '请输入昵称', trigger: 'blur' },
    { min: 2, max: 20, message: '昵称长度 2-20 位', trigger: 'blur' }
  ],
  gender: [{ required: true, message: '请选择性别', trigger: 'change' }],
  password: [
    { required: true, message: '请输入密码', trigger: 'blur' },
    { min: 6, max: 20, message: '密码长度 6-20 位', trigger: 'blur' }
  ],
  confirmPassword: [
    { required: true, message: '请再次输入密码', trigger: 'blur' },
    { validator: validateConfirm, trigger: 'blur' }
  ],
  agree: [{ validator: validateAgree, trigger: 'change' }]
}

async function onRegister() {
  if (!formRef.value) return
  try {
    await formRef.value.validate()
  } catch (e) {
    return
  }
  loading.value = true
  try {
    await register({
      phone: form.phone,
      password: form.password,
      nickname: form.nickname,
      gender: form.gender
    })
    ElMessage.success('注册成功！请完善个人资料，帮你找到更合适的Meeture ✨')
    setTimeout(() => router.push('/register/complete-profile'), 900)
  } catch (e) {
    // 忽略
  } finally {
    loading.value = false
  }
}
</script>

<style lang="scss" scoped>
.register-page {
  position: relative;
  min-height: 100vh;
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  background: linear-gradient(135deg, #c4a8ff 0%, #ff9ec4 100%);
  overflow: hidden;
  padding: 30px 20px;
}

.blob {
  position: absolute;
  border-radius: 50%;
  filter: blur(8px);
  opacity: 0.55;
  pointer-events: none;
  animation: floatMove 9s ease-in-out infinite;
}
.blob-1 {
  width: 240px;
  height: 240px;
  background: radial-gradient(circle, #fff 0%, rgba(255, 255, 255, 0) 70%);
  top: 6%;
  right: 8%;
}
.blob-2 {
  width: 180px;
  height: 180px;
  background: radial-gradient(circle, #ffd1e8 0%, rgba(255, 209, 232, 0) 70%);
  bottom: 10%;
  left: 10%;
  animation-delay: 1.5s;
}
.blob-3 {
  width: 120px;
  height: 120px;
  background: radial-gradient(circle, #e9d5ff 0%, rgba(233, 213, 255, 0) 70%);
  top: 30%;
  left: 22%;
  animation-delay: 3s;
}
.blob-4 {
  width: 90px;
  height: 90px;
  background: radial-gradient(circle, #ffe4f1 0%, rgba(255, 228, 241, 0) 70%);
  bottom: 28%;
  right: 24%;
  animation-delay: 4.5s;
}

.register-card {
  position: relative;
  z-index: 2;
  width: 100%;
  max-width: 440px;
  background: rgba(255, 255, 255, 0.96);
  backdrop-filter: blur(20px);
  border-radius: 24px;
  padding: 40px 40px 32px;
  box-shadow: 0 24px 60px rgba(168, 85, 247, 0.28);
  animation: cardIn 0.7s cubic-bezier(0.22, 1, 0.36, 1);
}

@keyframes cardIn {
  from {
    opacity: 0;
    transform: translateY(30px) scale(0.97);
  }
  to {
    opacity: 1;
    transform: translateY(0) scale(1);
  }
}

.brand {
  text-align: center;
  margin-bottom: 24px;

  .brand-logo {
    width: 60px;
    height: 60px;
    margin: 0 auto 10px;
    border-radius: 18px;
    background: linear-gradient(135deg, #ff6b9d 0%, #a855f7 100%);
    display: flex;
    align-items: center;
    justify-content: center;
    font-size: 30px;
    color: #fff;
    box-shadow: 0 10px 24px rgba(255, 107, 157, 0.45);
  }

  .brand-title {
    font-size: 26px;
    font-weight: 800;
    margin: 0 0 5px;
  }

  .brand-sub {
    font-size: 14px;
    color: #9a9aaa;
    margin: 0;
  }
}

.gender-group {
  display: flex;
  gap: 20px;

  .gender-opt {
    font-weight: 600;
    &.female {
      color: #ec4899;
    }
    &.male {
      color: #3b82f6;
    }
  }
}

.protocol {
  color: #a855f7;
  &:hover {
    text-decoration: underline;
  }
}

.register-btn {
  width: 100%;
  height: 48px;
  border: none;
  border-radius: 14px;
  background: linear-gradient(135deg, #ff6b9d 0%, #a855f7 100%);
  color: #fff;
  font-size: 16px;
  font-weight: 700;
  letter-spacing: 2px;
  cursor: pointer;
  transition: all 0.3s ease;
  box-shadow: 0 8px 22px rgba(255, 107, 157, 0.4);
  display: flex;
  align-items: center;
  justify-content: center;
  margin-top: 8px;

  &:hover:not(.loading) {
    transform: translateY(-2px);
    box-shadow: 0 12px 28px rgba(168, 85, 247, 0.5);
  }
  &.loading {
    cursor: wait;
  }
}

.loader {
  width: 22px;
  height: 22px;
  border: 2.5px solid rgba(255, 255, 255, 0.4);
  border-top-color: #fff;
  border-radius: 50%;
  animation: spinSlow 0.8s linear infinite;
}

.bottom-link {
  text-align: center;
  margin-top: 20px;
  font-size: 14px;
  color: #8a8a9a;

  .link {
    color: #ff4f8b;
    font-weight: 600;
    &:hover {
      text-decoration: underline;
    }
  }
}

.copyright {
  position: relative;
  z-index: 2;
  margin-top: 24px;
  font-size: 12px;
  color: rgba(255, 255, 255, 0.85);
}

.pwd-toggle {
  cursor: pointer;
  color: #aaa;
  &:hover {
    color: #ff4f8b;
  }
}

:deep(.el-input__wrapper) {
  padding: 4px 14px;
  border-radius: 12px !important;
}
:deep(.el-form-item) {
  margin-bottom: 18px;
}
:deep(.el-form-item__label) {
  padding-bottom: 4px;
  font-weight: 600;
  color: #4a4a5a;
  font-size: 14px;
}

/* ================== RegisterView 响应式 ================== */
@media (max-width: 1023px) {
  .register-page { min-height: 100dvh; }
  .bg-blob { opacity: 0.55; }
  .register-box {
    width: min(480px, 92vw);
    padding: 30px 28px;
  }
  .register-grid { grid-template-columns: 1fr !important; gap: 0 !important; }
}
@media (max-width: 767px) {
  .register-box {
    width: 94vw;
    padding: 22px 18px;
    border-radius: 18px;
  }
  .logo-wrap .logo-icon { font-size: 38px; }
  .app-title { font-size: 21px; }
  .app-slogan { font-size: 12.5px; }
  .section-title { font-size: 17px; margin: 14px 0 12px; }
  :deep(.el-form-item) { margin-bottom: 14px; }
  :deep(.el-form-item__label) { font-size: 13px; }
  .btn-primary { height: 44px; font-size: 14.5px; }
  .footer-links { flex-direction: column; align-items: center; gap: 8px; margin-top: 12px; }
  .copyright { margin-top: 18px; font-size: 11.5px; }
}
@media (max-width: 479px) {
  .register-box {
    width: 100vw;
    margin: 10px 0 0;
    border-radius: 18px 18px 0 0;
    padding: 18px 16px 24px;
    box-shadow: 0 -8px 24px rgba(168, 85, 247, 0.18);
  }
  .logo-wrap { gap: 6px; }
  .logo-wrap .logo-icon { font-size: 32px; }
  .app-title { font-size: 18px; }
  .app-slogan { font-size: 12px; }
  .section-title { font-size: 16px; }
  .avatar-select { gap: 10px; }
  .avatar-opt { width: 50px; height: 50px; --opt-size: 46px; }
}
</style>

<style lang="scss">
/* ============================================================
   注册页-协议弹窗（使用 Teleport，需全局样式才能生效）
   ============================================================ */
.el-dialog.protocol-dialog {
  /* 位置：块级水平居中 + 顶部留 5vh 安全边（对 relative 容器唯一正确的写法） */
  margin: 5vh auto 0 !important;
  top: 0 !important;
  left: auto !important;
  right: auto !important;
  transform: none !important;
  /* 尺寸 */
  width: min(720px, 94vw) !important;
  max-width: min(720px, 94vw) !important;
  max-height: 90vh !important;
  height: auto !important;
  /* Flex 列布局 */
  display: flex !important;
  flex-direction: column !important;
  align-items: stretch !important;
  overflow: hidden !important;
  box-sizing: border-box !important;
  border-radius: 20px !important;
  padding: 0 !important;
  background: linear-gradient(180deg, #0F172A 0%, #131430 100%);
  border: 1px solid rgba(148,163,184,0.12) !important;
  box-shadow:
    inset 0 1px 0 rgba(255,255,255,0.06),
    0 24px 64px rgba(6,182,212,0.22),
    0 18px 42px rgba(139,92,246,0.20);
}
.el-dialog.protocol-dialog .el-dialog__header {
  padding: 0 !important;
  margin: 0 !important;
  flex: 0 0 auto !important;
}
.el-dialog.protocol-dialog .el-dialog__headerbtn { display: none !important; }
.el-dialog.protocol-dialog .el-dialog__body {
  flex: 1 1 auto !important;
  min-height: 0 !important;
  max-height: calc(90vh - 64px) !important;
  overflow-y: auto !important;
  overflow-x: hidden !important;
  padding: 0 28px 24px !important;
  margin: 0 !important;
  scrollbar-width: thin;
  scrollbar-color: rgba(168,85,247,0.35) transparent;
}
.el-dialog.protocol-dialog .el-dialog__body::-webkit-scrollbar { width: 8px; background: transparent; }
.el-dialog.protocol-dialog .el-dialog__body::-webkit-scrollbar-thumb {
  background: linear-gradient(180deg, #c084fc 0%, #f472b6 100%);
  border-radius: 4px; min-height: 40px;
}

/* 自定义 header */
.proto-header {
  display: flex; align-items: center; justify-content: space-between;
  padding: 18px 28px;
  background: linear-gradient(135deg, rgba(6,182,212,0.14) 0%, rgba(236,72,153,0.12) 100%);
  border-bottom: 1px solid rgba(148,163,184,0.08);
}
.proto-header .proto-title { font-size: 18px; font-weight: 700; color: #F1F5F9; font-family: var(--meeture-font-display); }
.proto-header .proto-close {
  width: 32px; height: 32px; border: none; border-radius: 50%;
  background: rgba(168,85,247,0.1); color: #a855f7;
  font-size: 20px; line-height: 1; cursor: pointer;
  transition: all 0.2s;
}
.proto-header .proto-close:hover { background: #a855f7; color: #fff; }

/* 正文 */
.proto-body {
  padding-top: 18px;
  color: #CBD5E1;
  line-height: 1.75;
  font-size: 14px;
}
.proto-body .proto-updated {
  font-size: 12px; color: #9A9AAA;
  padding: 6px 12px;
  background: #F3F4F6;
  border-radius: 8px;
  display: inline-block;
  margin-bottom: 16px;
}
.proto-body .proto-important-box {
  padding: 12px 16px;
  background: linear-gradient(135deg, rgba(245,158,11,0.22) 0%, rgba(236,72,153,0.20) 100%);
  border-left: 4px solid #F59E0B;
  border-radius: 10px;
  font-size: 13px;
  color: #FDE68A;
  margin-bottom: 18px;
}
.proto-body .proto-h3 {
  font-size: 16px; font-weight: 700;
  color: #67E8F9;
  margin: 22px 0 10px;
  padding-left: 10px;
  border-left: 4px solid #EC4899;
  line-height: 1.3;
}
.proto-body .proto-p {
  margin: 8px 0;
  text-indent: 2em;
}
.proto-body .proto-ul {
  margin: 8px 0 8px 2em;
  padding-left: 0;
  list-style: none;
}
.proto-body .proto-ul li {
  position: relative;
  padding-left: 18px;
  margin-bottom: 6px;
  line-height: 1.7;
}
.proto-body .proto-ul li::before {
  content: '';
  position: absolute;
  left: 0; top: 10px;
  width: 8px; height: 8px;
  border-radius: 50%;
  background: linear-gradient(135deg, #a855f7 0%, #ec4899 100%);
  box-shadow: 0 0 0 3px rgba(168,85,247,0.12);
}
.proto-body .proto-bottom-tip {
  margin-top: 26px;
  padding: 14px 18px;
  text-align: center;
  background: linear-gradient(135deg, rgba(6,182,212,0.16) 0%, rgba(236,72,153,0.16) 100%);
  border-radius: 12px;
  color: #C4B5FD;
  font-weight: 500;
  font-size: 13.5px;
}

@media (max-width: 767px) {
  .el-dialog.protocol-dialog {
    margin: 4vh auto 0 !important;
    top: 0 !important;
    max-height: 92vh !important;
  }
  .el-dialog.protocol-dialog .el-dialog__body {
    padding: 0 16px 16px !important;
    max-height: calc(92vh - 56px) !important;
  }
  .proto-header { padding: 14px 16px; }
  .proto-header .proto-title { font-size: 16px; }
  .proto-body { padding-top: 12px; font-size: 13px; }
  .proto-body .proto-h3 { font-size: 14.5px; }
}
</style>