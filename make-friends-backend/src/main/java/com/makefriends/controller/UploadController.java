package com.makefriends.controller;

import com.makefriends.common.Result;
import io.minio.MinioClient;
import io.minio.PutObjectArgs;
import org.slf4j.Logger;
import org.slf4j.LoggerFactory;
import org.springframework.beans.factory.annotation.Value;
import org.springframework.web.bind.annotation.PostMapping;
import org.springframework.web.bind.annotation.RequestMapping;
import org.springframework.web.bind.annotation.RequestParam;
import org.springframework.web.bind.annotation.RestController;
import org.springframework.web.multipart.MultipartFile;

import java.io.File;
import java.io.IOException;
import java.io.InputStream;
import java.util.HashMap;
import java.util.Map;
import java.util.UUID;

@RestController
@RequestMapping("/upload")
public class UploadController {

    private static final Logger log = LoggerFactory.getLogger(UploadController.class);

    private final MinioClient minioClient;

    public UploadController(MinioClient minioClient) {
        this.minioClient = minioClient;
    }

    @Value("${file.upload.path}")
    private String uploadPath;

    @Value("${file.upload.url-prefix}")
    private String urlPrefix;

    @Value("${minio.bucket:make-friends}")
    private String bucket;

    @Value("${minio.public-url:http://localhost:9000/make-friends}")
    private String publicUrl;

    @Value("${minio.enabled:true}")
    private boolean minioEnabled;

    @PostMapping("/image")
    public Result<Map<String, String>> uploadImage(@RequestParam("file") MultipartFile file) {
        if (file == null || file.isEmpty()) {
            throw new IllegalArgumentException("上传文件不能为空");
        }
        String originalFilename = file.getOriginalFilename();
        if (originalFilename == null) {
            throw new IllegalArgumentException("文件名不能为空");
        }
        String suffix = "";
        int dotIndex = originalFilename.lastIndexOf('.');
        if (dotIndex >= 0) {
            suffix = originalFilename.substring(dotIndex);
        }
        String allowedSuffixes = ".jpg.jpeg.png.gif.bmp.webp";
        if (!allowedSuffixes.contains(suffix.toLowerCase())) {
            throw new IllegalArgumentException("仅支持图片格式: jpg, jpeg, png, gif, bmp, webp");
        }

        String newFilename = UUID.randomUUID().toString().replace("-", "") + suffix;

        // 优先上传 MinIO；失败则回退本地磁盘
        if (minioEnabled) {
            try {
                String objectName = "images/" + newFilename;
                try (InputStream in = file.getInputStream()) {
                    minioClient.putObject(
                            PutObjectArgs.builder()
                                    .bucket(bucket)
                                    .object(objectName)
                                    .stream(in, file.getSize(), -1)
                                    .contentType(file.getContentType())
                                    .build());
                }
                Map<String, String> result = new HashMap<>();
                result.put("url", publicUrl + "/" + objectName);
                result.put("filename", newFilename);
                result.put("storage", "minio");
                return Result.ok(result);
            } catch (Exception e) {
                log.warn("[MinIO] upload failed, fallback to local: {}", e.getMessage());
            }
        }

        // fallback：本地磁盘
        File dir = new File(uploadPath);
        if (!dir.exists() && !dir.mkdirs()) {
            throw new RuntimeException("创建上传目录失败");
        }
        File destFile = new File(dir, newFilename);
        try {
            file.transferTo(destFile);
        } catch (IOException e) {
            throw new RuntimeException("文件上传失败: " + e.getMessage());
        }
        Map<String, String> result = new HashMap<>();
        result.put("url", urlPrefix + newFilename);
        result.put("filename", newFilename);
        result.put("storage", "local");
        return Result.ok(result);
    }
}
