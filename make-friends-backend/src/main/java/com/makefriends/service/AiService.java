package com.makefriends.service;

import com.makefriends.vo.SoulMatchVO;

/**
 * AI 服务接口：灵魂匹配、内容润色、回复建议、安全审核等
 */
public interface AiService {

    /**
     * AI 灵魂匹配：计算当前登录用户和目标用户的契合度
     *
     * @param targetUserId  被匹配的用户ID（对方）
     * @param forceRefresh  是否强制刷新（忽略Redis/本地缓存）
     * @return SoulMatchVO  包含分数、等级、维度、理由、破冰话术等
     */
    SoulMatchVO soulMatch(Long targetUserId, boolean forceRefresh);
}