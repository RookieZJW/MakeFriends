package com.makefriends.controller;

import cn.dev33.satoken.annotation.SaCheckLogin;
import com.makefriends.common.Result;
import com.makefriends.service.AiService;
import com.makefriends.vo.SoulMatchVO;
import io.swagger.v3.oas.annotations.Operation;
import io.swagger.v3.oas.annotations.Parameter;
import io.swagger.v3.oas.annotations.tags.Tag;
import lombok.extern.slf4j.Slf4j;
import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.web.bind.annotation.*;

/**
 * AI 功能控制器
 * 所有接口均需要登录态，请求会路由到 Python Flask AI 微服务执行真正的推理
 */
@Slf4j
@Tag(name = "AI 功能", description = "灵魂匹配、回复建议、内容润色等AI能力")
@RestController
@RequestMapping("/ai")
public class AiController {

    @Autowired
    private AiService aiService;

    /**
     * AI 灵魂匹配：计算我和目标用户的契合度
     * 结果包含：总分数、匹配等级、4维度分数、契合理由、磨合风险、破冰话术
     *
     * @param targetUserId  目标用户ID（对方）
     * @param forceRefresh  是否强制刷新（忽略缓存，默认false）
     */
    @SaCheckLogin
    @Operation(summary = "AI 灵魂匹配", description = "计算当前登录用户和目标用户的灵魂契合度，返回分数、维度、理由和破冰话术")
    @PostMapping("/soul-match/{targetUserId:\\d+}")
    public Result<SoulMatchVO> soulMatch(
            @Parameter(description = "对方用户ID", required = true)
            @PathVariable Long targetUserId,
            @Parameter(description = "是否强制刷新（忽略缓存）")
            @RequestParam(defaultValue = "false") boolean forceRefresh) {
        try {
            SoulMatchVO vo = aiService.soulMatch(targetUserId, forceRefresh);
            return Result.ok(vo);
        } catch (IllegalArgumentException e) {
            return Result.fail(400, e.getMessage());
        } catch (Exception e) {
            log.error("AI soul-match API failed", e);
            return Result.fail(500, "AI匹配服务暂时不可用：" + e.getMessage());
        }
    }
}