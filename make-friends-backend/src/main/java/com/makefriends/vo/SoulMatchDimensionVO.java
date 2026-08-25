package com.makefriends.vo;

import lombok.Data;
import java.io.Serializable;

/**
 * AI 灵魂匹配 - 单维度分数VO
 */
@Data
public class SoulMatchDimensionVO implements Serializable {
    private static final long serialVersionUID = 1L;

    /** 维度名称，如：兴趣爱好、价值观与生活方式 */
    private String name;

    /** 分数 0-100 */
    private Integer score;

    /** 一句话原因 */
    private String reason;
}