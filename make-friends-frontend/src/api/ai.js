import request from './request'

/**
 * AI 灵魂匹配：计算我和目标用户的契合度
 * @param {number|string} targetUserId 对方用户ID
 * @param {boolean} forceRefresh 是否忽略缓存强制刷新
 */
export function soulMatch(targetUserId, forceRefresh = false) {
  return request({
    url: `/ai/soul-match/${targetUserId}`,
    method: 'post',
    params: { forceRefresh },
    timeout: 120000
  })
}