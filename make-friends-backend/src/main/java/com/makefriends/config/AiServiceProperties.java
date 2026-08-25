package com.makefriends.config;

import lombok.Data;
import org.springframework.boot.context.properties.ConfigurationProperties;
import org.springframework.stereotype.Component;

/**
 * AI 微服务（Python Flask）配置属性
 */
@Data
@Component
@ConfigurationProperties(prefix = "mf.ai")
public class AiServiceProperties {

    /** 是否启用AI服务，false时走本地规则保底 */
    private boolean enabled = true;

    /** Python AI 服务地址 */
    private String baseUrl = "http://127.0.0.1:5000";

    /** 服务之间鉴权 Header X-AI-API-Key */
    private String apiSecret = "makefriends-ai-secret-2026-rokbj";

    /** 连接超时 ms */
    private int connectTimeout = 3000;

    /** 读取超时 ms（DeepSeek 推理可能较慢，给大点） */
    private int readTimeout = 35000;

    /** 失败重试次数（除首次外额外重试次数） */
    private int retryCount = 1;
}