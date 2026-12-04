package com.makefriends.common;

import cn.dev33.satoken.exception.NotLoginException;
import cn.dev33.satoken.exception.NotPermissionException;
import org.slf4j.Logger;
import org.slf4j.LoggerFactory;
import org.springframework.validation.BindException;
import org.springframework.validation.FieldError;
import org.springframework.web.HttpRequestMethodNotSupportedException;
import org.springframework.web.bind.MethodArgumentNotValidException;
import org.springframework.web.method.annotation.MethodArgumentTypeMismatchException;
import org.springframework.web.bind.annotation.ExceptionHandler;
import org.springframework.web.servlet.resource.NoResourceFoundException;
import io.github.resilience4j.circuitbreaker.CallNotPermittedException;
import jakarta.servlet.http.HttpServletResponse;
import org.springframework.dao.DuplicateKeyException;
import org.springframework.http.HttpStatus;
import org.springframework.web.bind.annotation.ResponseStatus;
import org.springframework.web.bind.annotation.RestControllerAdvice;

import java.util.stream.Collectors;

@RestControllerAdvice
public class GlobalExceptionHandler {

    private static final Logger log = LoggerFactory.getLogger(GlobalExceptionHandler.class);

    @ExceptionHandler(NotLoginException.class)
    public Result<Void> handleNotLoginException(NotLoginException e) {
        log.warn("未登录: {}", e.getMessage());
        return Result.fail(401, "未登录或登录已过期");
    }

    @ExceptionHandler(NotPermissionException.class)
    public Result<Void> handleNotPermissionException(NotPermissionException e) {
        log.warn("无权限: {}", e.getMessage());
        return Result.fail(403, "无权限访问");
    }

    @ExceptionHandler(MethodArgumentNotValidException.class)
    public Result<Void> handleValidException(MethodArgumentNotValidException e) {
        String msg = e.getBindingResult().getFieldErrors().stream()
                .map(FieldError::getDefaultMessage)
                .collect(Collectors.joining(", "));
        log.warn("参数校验失败: {}", msg);
        return Result.fail(400, msg);
    }

    @ExceptionHandler(BindException.class)
    public Result<Void> handleBindException(BindException e) {
        String msg = e.getBindingResult().getFieldErrors().stream()
                .map(FieldError::getDefaultMessage)
                .collect(Collectors.joining(", "));
        log.warn("参数绑定失败: {}", msg);
        return Result.fail(400, msg);
    }

    @ExceptionHandler(IllegalArgumentException.class)
    public Result<Void> handleIllegalArgumentException(IllegalArgumentException e) {
        log.warn("非法参数: {}", e.getMessage());
        return Result.fail(400, e.getMessage());
    }

    @ExceptionHandler(NoResourceFoundException.class)
    @org.springframework.web.bind.annotation.ResponseStatus(org.springframework.http.HttpStatus.NOT_FOUND)
    public Result<Void> handle404(NoResourceFoundException e) {
        log.warn("404资源不存在: {} {}", e.getHttpMethod(), e.getResourcePath());
        return Result.fail(404, "请求的资源不存在");
    }

    @ExceptionHandler(DuplicateKeyException.class)
    public Result<Void> handleDuplicateKeyException(DuplicateKeyException e) {
        log.warn("唯一键冲突（重复提交）: {}", e.getMessage());
        return Result.fail(409, "操作过于频繁，请勿重复提交");
    }


    @ExceptionHandler(TooManyRequestsException.class)
    @ResponseStatus(HttpStatus.TOO_MANY_REQUESTS)
    public Result<Void> handleTooMany(TooManyRequestsException e, HttpServletResponse resp) {
        long sec = e.getRetryAfterSeconds() <= 0 ? 60 : e.getRetryAfterSeconds();
        resp.setHeader("Retry-After", String.valueOf(sec));
        log.warn("[429] 限流触发: {}  retryAfter={}s", e.getMessage(), sec);
        return Result.fail(429, e.getMessage() + "（" + sec + "秒后重试）");
    }

    @ExceptionHandler(CallNotPermittedException.class)
    @ResponseStatus(HttpStatus.SERVICE_UNAVAILABLE)
    public Result<Void> handleCBOpen(CallNotPermittedException e, HttpServletResponse resp) {
        resp.setStatus(503);
        log.warn("[CB-OPEN] 熔断打开：{}  快速失败避免雪崩", e.getMessage());
        return Result.fail(503, "系统繁忙，请稍后重试");
    }

    @ExceptionHandler(io.github.resilience4j.ratelimiter.RequestNotPermitted.class)
    @ResponseStatus(HttpStatus.TOO_MANY_REQUESTS)
    public Result<Void> handleR4jRL(io.github.resilience4j.ratelimiter.RequestNotPermitted e, HttpServletResponse resp) {
        resp.setStatus(429);
        log.warn("[RL-R4J] Resilience4j RateLimiter 触发: {}", e.getMessage());
        return Result.fail(429, "系统繁忙，请求被限流，请稍后重试");
    }
    /**
     * 路径变量类型不匹配：例如把 "heartbeat" 字符串传给期望 Long 的 @PathVariable，
     * 统一返回 400 友好信息而不是 500 系统异常
     */
    @ExceptionHandler(MethodArgumentTypeMismatchException.class)
    @ResponseStatus(HttpStatus.BAD_REQUEST)
    public Result<Void> handleTypeMismatch(MethodArgumentTypeMismatchException e) {
        String name = e.getName() != null ? e.getName() : "参数";
        String required = e.getRequiredType() != null ? e.getRequiredType().getSimpleName() : "目标类型";
        log.warn("路径/参数类型不匹配: name={} required={} value={}", name, required, e.getValue());
        return Result.fail(400, name + " 类型错误，期望 " + required);
    }

    /**
     * HTTP 方法不支持：例如给 POST 心跳接口发 GET，避免前端看到 500 红色提示认为挂了
     */
    @ExceptionHandler(HttpRequestMethodNotSupportedException.class)
    @ResponseStatus(HttpStatus.METHOD_NOT_ALLOWED)
    public Result<Void> handleMethodNotSupported(HttpRequestMethodNotSupportedException e) {
        log.warn("HTTP 方法不支持: method={} supported={}", e.getMethod(), e.getSupportedHttpMethods());
        return Result.fail(405, "请求方法不支持: " + e.getMethod());
    }

    @ExceptionHandler(RuntimeException.class)
    public Result<Void> handleRuntimeException(RuntimeException e) {
        log.error("运行时异常: ", e);
        String detail = e.getClass().getSimpleName() + ": " + e.getMessage();
        return Result.fail(500, "系统异常：" + detail);
    }

    @ExceptionHandler(Exception.class)
    public Result<Void> handleException(Exception e) {
        log.error("系统异常: ", e);
        String detail = e.getClass().getSimpleName() + ": " + e.getMessage();
        Throwable cause = e.getCause();
        while (cause != null) {
            detail += " | caused by " + cause.getClass().getSimpleName() + ": " + cause.getMessage();
            cause = cause.getCause();
            if (detail.length() > 500) break;
        }
        return Result.fail(500, "系统异常：" + detail);
    }
}
