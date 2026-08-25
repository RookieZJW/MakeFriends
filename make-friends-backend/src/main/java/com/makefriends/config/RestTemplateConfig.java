package com.makefriends.config;

import org.springframework.boot.web.client.RestTemplateBuilder;
import org.springframework.context.annotation.Bean;
import org.springframework.context.annotation.Configuration;
import org.springframework.web.client.RestTemplate;
import java.time.Duration;

/**
 * RestTemplate 配置（用于调用 Python AI 微服务）
 */
@Configuration
public class RestTemplateConfig {

    @Bean("aiRestTemplate")
    public RestTemplate aiRestTemplate(AiServiceProperties props) {
        return new RestTemplateBuilder()
                .setConnectTimeout(Duration.ofMillis(props.getConnectTimeout()))
                .setReadTimeout(Duration.ofMillis(props.getReadTimeout()))
                .defaultHeader("Content-Type", "application/json")
                .defaultHeader("X-AI-API-Key", props.getApiSecret())
                .build();
    }
}