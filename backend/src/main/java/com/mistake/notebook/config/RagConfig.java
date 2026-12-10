package com.mistake.notebook.config;

import lombok.Data;
import org.springframework.boot.context.properties.ConfigurationProperties;
import org.springframework.stereotype.Component;

/**
 * 本机 RAG HTTP 服务。检索进程单独跑，网页后端只调用它。
 */
@Data
@Component
@ConfigurationProperties(prefix = "rag")
public class RagConfig {

    private boolean enabled = true;

    private String baseUrl = "http://127.0.0.1:8091";

    private String token = "local-dev";

    private int topK = 3;
}
