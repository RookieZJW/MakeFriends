package com.makefriends.service.impl;

import cn.dev33.satoken.stp.StpUtil;
import com.fasterxml.jackson.core.type.TypeReference;
import com.fasterxml.jackson.databind.DeserializationFeature;
import com.fasterxml.jackson.databind.JsonNode;
import com.fasterxml.jackson.databind.ObjectMapper;
import com.makefriends.common.RedisCacheService;
import com.makefriends.config.AiServiceProperties;
import com.makefriends.entity.User;
import com.makefriends.mapper.UserMapper;
import com.makefriends.service.AiService;
import com.makefriends.vo.SoulMatchDimensionVO;
import com.makefriends.vo.SoulMatchVO;
import lombok.extern.slf4j.Slf4j;
import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.beans.factory.annotation.Qualifier;
import org.springframework.http.*;
import org.springframework.stereotype.Service;
import org.springframework.web.client.RestTemplate;

import java.util.*;
import java.util.concurrent.TimeUnit;
import java.util.stream.Collectors;

/**
 * AI 服务实现：通过 RestTemplate 调用 Python Flask AI 微服务
 * 带失败降级（规则保底）+ Redis 缓存 + 简单重试
 */
@Slf4j
@Service
public class AiServiceImpl implements AiService {

    @Autowired
    @Qualifier("aiRestTemplate")
    private RestTemplate aiRestTemplate;

    @Autowired
    private AiServiceProperties aiProps;

    @Autowired
    private UserMapper userMapper;

    @Autowired(required = false)
    private RedisCacheService redisCacheService;

    private static final ObjectMapper MAPPER = new ObjectMapper()
            .configure(DeserializationFeature.FAIL_ON_UNKNOWN_PROPERTIES, false);

    private static final String CACHE_PREFIX = "mf:ai:soulmatch:";

    @Override
    public SoulMatchVO soulMatch(Long targetUserId, boolean forceRefresh) {
        Long myId = StpUtil.getLoginIdAsLong();
        User me = userMapper.selectById(myId);
        User peer = userMapper.selectById(targetUserId);
        if (me == null || peer == null) {
            throw new IllegalArgumentException("用户不存在");
        }

        // 1) 缓存命中（未要求强制刷新时）
        String cacheKey = buildCacheKey(me, peer);
        if (!forceRefresh && redisCacheService != null) {
            try {
                String cached = redisCacheService.get(cacheKey);
                if (cached != null && !cached.isEmpty()) {
                    Map<String, Object> cachedMap = MAPPER.readValue(cached, new TypeReference<Map<String, Object>>() {});
                    SoulMatchVO vo = parseFromMap(cachedMap);
                    vo.setUsedCache(true);
                    return vo;
                }
            } catch (Exception e) {
                log.warn("AI soulmatch cache read failed: {}", e.getMessage());
            }
        }

        SoulMatchVO result;
        if (aiProps.isEnabled()) {
            // 2) 调用 Python AI 微服务（带简单重试）
            Map<String, Object> payload = new HashMap<>();
            payload.put("user_a", snapshot(me));
            payload.put("user_b", snapshot(peer));
            payload.put("force_refresh", forceRefresh);

            Map<String, Object> pyResp = null;
            Exception lastEx = null;
            int maxAttempts = 1 + Math.max(0, aiProps.getRetryCount());
            for (int i = 0; i < maxAttempts; i++) {
                try {
                    pyResp = callPythonAi(payload);
                    if (pyResp != null) break;
                } catch (Exception e) {
                    lastEx = e;
                    log.warn("AI soulmatch attempt {}/{} failed: {}", i + 1, maxAttempts, e.getMessage());
                }
            }
            if (pyResp == null) {
                log.warn("All AI attempts failed, fallback to rule engine. Last error: {}",
                        lastEx == null ? "null" : lastEx.getMessage());
                result = ruleFallback(me, peer, lastEx == null ? "AI服务未返回" : lastEx.getMessage());
            } else {
                result = parseFromMap(pyResp);
            }
        } else {
            // 3) AI服务全局关闭，直接走规则
            result = ruleFallback(me, peer, "AI服务已在配置中禁用(mf.ai.enabled=false)");
        }

        // 4) 写缓存（3600秒，一小时）
        if (redisCacheService != null && result != null) {
            try {
                String json = MAPPER.writeValueAsString(result);
                redisCacheService.set(cacheKey, json, java.time.Duration.ofSeconds(3600));
            } catch (Exception e) {
                log.warn("AI soulmatch cache write failed: {}", e.getMessage());
            }
        }
        return result;
    }

    // ---------- 内部方法 ----------

    private Map<String, Object> callPythonAi(Map<String, Object> body) throws Exception {
        String url = aiProps.getBaseUrl().replaceAll("/$", "") + "/ai/soul-match";
        HttpHeaders headers = new HttpHeaders();
        headers.setContentType(MediaType.APPLICATION_JSON);
        headers.set("X-AI-API-Key", aiProps.getApiSecret());
        HttpEntity<Map<String, Object>> entity = new HttpEntity<>(body, headers);

        ResponseEntity<String> resp = aiRestTemplate.exchange(
                url, HttpMethod.POST, entity, String.class);
        if (!resp.getStatusCode().is2xxSuccessful() || resp.getBody() == null) {
            throw new RuntimeException("AI HTTP " + resp.getStatusCode());
        }
        JsonNode node = MAPPER.readTree(resp.getBody());
        if (node.has("detail") && !node.has("total_score")) {
            throw new RuntimeException("AI error: " + node.path("detail").asText());
        }
        return MAPPER.convertValue(node, new TypeReference<Map<String, Object>>() {});
    }

    /**
     * 规则保底版：不用AI，基于共同爱好、同城、年龄差等算出一个分数。
     * 和 Python _fallback_match 逻辑保持一致。
     */
    private SoulMatchVO ruleFallback(User a, User b, String reason) {
        Set<String> ah = hobbySet(a.getHobbies());
        Set<String> bh = hobbySet(b.getHobbies());
        int sameHobbies = 0;
        for (String h : ah) {
            if (bh.contains(h)) sameHobbies++;
        }
        boolean sameCity = a.getCity() != null && !a.getCity().isEmpty()
                && a.getCity().equals(b.getCity());
        int ageDiff = 999;
        if (a.getAge() != null && b.getAge() != null) {
            ageDiff = Math.abs(a.getAge() - b.getAge());
        }
        boolean ageOk = ageDiff >= 0 && ageDiff <= 10;
        int base = 55 + sameHobbies * 4 + (sameCity ? 8 : 0) + (ageOk ? 5 : 0);
        int score = Math.max(45, Math.min(85, base));
        String level;
        if (score >= 85) level = "天作之合";
        else if (score >= 72) level = "一拍即合";
        else if (score >= 60) level = "友好相识";
        else level = "有缘无分";

        List<SoulMatchDimensionVO> dims = new ArrayList<>();
        dims.add(dim("兴趣爱好", Math.min(100, 50 + sameHobbies * 10), "共同爱好 " + sameHobbies + " 个"));
        dims.add(dim("价值观与生活方式", Math.min(100, base - 5), "资料有限，默认中性偏积极（AI未返回时保底）"));
        dims.add(dim("性格与沟通风格", Math.min(100, base), "资料有限，暂未深度分析"));
        dims.add(dim("现实条件契合度", Math.min(100, 50 + (sameCity ? 15 : 0) + (ageOk ? 10 : 0)),
                (sameCity ? "同城，" : "异地，") + (ageOk ? "年龄接近" : "年龄相差较大")));

        String nickA = a.getNickname() != null ? a.getNickname() : "TA";
        String nickB = b.getNickname() != null ? b.getNickname() : "你好";
        String peerCity = b.getCity() != null ? b.getCity() : "";
        String peerHobby = bh.isEmpty() ? "生活" : bh.iterator().next();
        boolean peerIsStudent = b.getOccupation() != null && b.getOccupation().contains("学生");

        List<String> ice = new ArrayList<>();
        ice.add("嗨" + nickB + "！看你在" + peerCity + "，我是" + nickA + "，有机会周末一起出去玩吗？");
        ice.add("你的爱好里有 " + peerHobby + "，我也挺感兴趣的，能聊聊你一般怎么玩吗？");
        ice.add("看了你的签名，好像你是" + (peerIsStudent ? "学生党" : "上班族") + "，我也是！最近一般怎么解压？");

        SoulMatchVO vo = new SoulMatchVO();
        vo.setUserAId(a.getId());
        vo.setUserBId(b.getId());
        vo.setTotalScore(score);
        vo.setLevel(level);
        vo.setSummary("这是一份【规则保底版】匹配分析（AI调用失败：" + truncate(reason, 60) + "）。根据你们目前填写的资料，属于"
                + level + "档，建议先聊聊兴趣爱好和周末安排，破冰成功率会更高。");
        vo.setDimensions(dims);
        vo.setReasonsWhy(Arrays.asList("共同兴趣点有 " + sameHobbies + " 个，至少有话题", "城市和年龄没有硬伤"));
        vo.setRisks(Arrays.asList("资料还不够完整，建议都完善签名和爱好后再测一次", "性格维度还没深度分析，多聊两句再判断"));
        vo.setIcebreakers(ice);
        vo.setSuggestFirstTopic("聊聊周末一般怎么安排（吃饭/电影/探店/运动）");
        vo.setUsedCache(false);
        return vo;
    }

    private SoulMatchVO parseFromMap(Map<String, Object> m) {
        SoulMatchVO vo = new SoulMatchVO();
        vo.setUserAId(toLong(m.get("user_a_id")));
        vo.setUserBId(toLong(m.get("user_b_id")));
        vo.setTotalScore(clamp(m.get("total_score")));
        vo.setLevel(strOr(m.get("level"), "友好相识"));
        vo.setSummary(strOr(m.get("summary"), ""));
        List<Map<String, Object>> dimsRaw = (List<Map<String, Object>>) m.get("dimensions");
        if (dimsRaw != null) {
            vo.setDimensions(dimsRaw.stream().map(d -> dim(
                    strOr(d.get("name"), "未命名"),
                    clamp(d.get("score")),
                    strOr(d.get("reason"), "")
            )).collect(Collectors.toList()));
        } else {
            vo.setDimensions(new ArrayList<>());
        }
        vo.setReasonsWhy(toStrList(m.get("reasons_why")));
        vo.setRisks(toStrList(m.get("risks")));
        vo.setIcebreakers(toStrList(m.get("icebreakers")));
        vo.setSuggestFirstTopic(strOr(m.get("suggest_first_topic"), ""));
        vo.setUsedCache(Boolean.TRUE.equals(m.get("used_cache")));
        return vo;
    }

    // ---------- 工具方法 ----------

    private static SoulMatchDimensionVO dim(String name, Integer score, String reason) {
        SoulMatchDimensionVO d = new SoulMatchDimensionVO();
        d.setName(name);
        d.setScore(score);
        d.setReason(reason);
        return d;
    }

    private Map<String, Object> snapshot(User u) {
        Map<String, Object> s = new LinkedHashMap<>();
        s.put("id", u.getId());
        s.put("nickname", u.getNickname());
        s.put("age", u.getAge());
        s.put("gender", u.getGender());
        s.put("city", u.getCity());
        s.put("occupation", u.getOccupation());
        s.put("signature", u.getSignature());
        s.put("hobbies", u.getHobbies());
        s.put("height", u.getHeight());
        s.put("weight", u.getWeight());
        return s;
    }

    private String buildCacheKey(User a, User b) {
        long min = Math.min(a.getId(), b.getId());
        long max = Math.max(a.getId(), b.getId());
        String raw = min + ":" + max + ":"
                + a.getUpdatedAt() + ":" + b.getUpdatedAt();
        return CACHE_PREFIX + Integer.toHexString(raw.hashCode());
    }

    private static Set<String> hobbySet(String hobbies) {
        Set<String> set = new HashSet<>();
        if (hobbies == null || hobbies.isEmpty()) return set;
        for (String h : hobbies.replace("，", ",").split(",")) {
            h = h.trim();
            if (!h.isEmpty()) set.add(h);
        }
        return set;
    }

    private static int clamp(Object o) {
        if (o == null) return 60;
        try {
            int v = Integer.parseInt(o.toString());
            return Math.max(0, Math.min(100, v));
        } catch (Exception e) {
            return 60;
        }
    }

    private static Long toLong(Object o) {
        if (o == null) return null;
        try { return Long.parseLong(o.toString()); } catch (Exception e) { return null; }
    }

    private static String strOr(Object o, String def) {
        if (o == null) return def;
        String s = o.toString();
        return s.isEmpty() ? def : s;
    }

    private static List<String> toStrList(Object o) {
        if (o == null) return new ArrayList<>();
        if (o instanceof List) {
            return ((List<?>) o).stream().map(x -> x == null ? "" : x.toString())
                    .collect(Collectors.toList());
        }
        return new ArrayList<>();
    }

    private static String truncate(String s, int n) {
        if (s == null) return "";
        return s.length() <= n ? s : s.substring(0, n) + "...";
    }
}