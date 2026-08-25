package com.makefriends.vo;

import lombok.Data;
import java.io.Serializable;
import java.util.List;

/**
 * AI 灵魂匹配总结果 VO
 */
@Data
public class SoulMatchVO implements Serializable {
    private static final long serialVersionUID = 1L;

    /** 用户A ID（发起方） */
    private Long userAId;

    /** 用户B ID（被匹配方） */
    private Long userBId;

    /** 总匹配分 0-100 */
    private Integer totalScore;

    /** 匹配等级：灵魂伴侣/天作之合/一拍即合/友好相识/有缘无分 */
    private String level;

    /** 2-3 句温暖真诚的总结 */
    private String summary;

    /** 各维度打分 */
    private List<SoulMatchDimensionVO> dimensions;

    /** 为什么合得来的 3 条理由 */
    private List<String> reasonsWhy;

    /** 需要磨合的点 */
    private List<String> risks;

    /** 破冰开场白 3 条（结合两人特点） */
    private List<String> icebreakers;

    /** 最建议聊的第一个话题 */
    private String suggestFirstTopic;

    /** 是否命中Redis缓存 */
    private Boolean usedCache;
}