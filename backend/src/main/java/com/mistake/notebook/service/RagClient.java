package com.mistake.notebook.service;

import com.fasterxml.jackson.databind.JsonNode;
import com.fasterxml.jackson.databind.ObjectMapper;
import com.mistake.notebook.config.RagConfig;
import com.mistake.notebook.entity.Question;
import lombok.RequiredArgsConstructor;
import lombok.extern.slf4j.Slf4j;
import org.springframework.stereotype.Service;

import java.net.URI;
import java.net.http.HttpClient;
import java.net.http.HttpRequest;
import java.net.http.HttpResponse;
import java.time.Duration;
import java.util.ArrayList;
import java.util.LinkedHashMap;
import java.util.List;
import java.util.Map;

/**
 * 调用 modular RAG 的 HTTP 接口。服务没启动或超时就当没有检索结果，答疑照常进行。
 */
@Service
@RequiredArgsConstructor
@Slf4j
public class RagClient {

    private final RagConfig ragConfig;
    private final ObjectMapper objectMapper;

    private final HttpClient httpClient = HttpClient.newBuilder()
            .connectTimeout(Duration.ofSeconds(2))
            .build();

    public Hit search(Long userId, String query) {
        if (!usable(userId) || query == null || query.isBlank()) {
            return Hit.empty();
        }
        try {
            Map<String, Object> body = new LinkedHashMap<>();
            body.put("query", query);
            body.put("user_id", String.valueOf(userId));
            body.put("top_k", ragConfig.getTopK());
            JsonNode root = post("/v1/query", body, Duration.ofSeconds(8));
            if (root == null) {
                return Hit.empty();
            }
            List<Map<String, Object>> citations = new ArrayList<>();
            for (JsonNode item : root.path("citations")) {
                Map<String, Object> citation = new LinkedHashMap<>();
                citation.put("index", item.path("index").asInt());
                citation.put("chunkId", item.path("chunk_id").asText(""));
                citation.put("questionId", item.path("question_id").asText(""));
                citation.put("title", item.path("title").asText("错题"));
                citation.put("text", item.path("text").asText(""));
                citation.put("snippet", item.path("snippet").asText(""));
                citation.put("score", item.path("score").asDouble());
                citation.put("imageUrl", item.path("image_url").asText(""));
                citations.add(citation);
            }
            JsonNode traceNode = root.path("trace");
            Map<String, Object> trace = new LinkedHashMap<>();
            if (traceNode.isObject()) {
                trace.put("denseCount", traceNode.path("dense_count").asInt());
                trace.put("sparseCount", traceNode.path("sparse_count").asInt());
                trace.put("fusionCount", traceNode.path("fusion_count").asInt());
                trace.put("usedFallback", traceNode.path("used_fallback").asBoolean());
                trace.put("rerank", traceNode.path("rerank").asText("none"));
                trace.put("rrfK", traceNode.path("rrf_k").asInt(60));
                trace.put("mode", traceNode.path("mode").asText("rerank"));
                trace.put("retrievalMs", traceNode.path("retrieval_ms").asInt());
                trace.put("rerankBefore", textList(traceNode.path("rerank_before")));
                trace.put("rerankAfter", textList(traceNode.path("rerank_after")));
            }
            return new Hit(citations, trace);
        } catch (Exception e) {
            log.warn("RAG 查询失败，改为不带检索回答：{}", e.getMessage());
            return Hit.empty();
        }
    }

    public record Hit(List<Map<String, Object>> citations, Map<String, Object> trace) {
        public static Hit empty() {
            return new Hit(List.of(), Map.of());
        }
    }

    public String promptBlock(List<Map<String, Object>> citations) {
        if (citations == null || citations.isEmpty()) {
            return "";
        }
        StringBuilder block = new StringBuilder("\n【检索到的错题原文】\n");
        for (Map<String, Object> citation : citations) {
            block.append("[").append(citation.get("index")).append("] ")
                    .append(citation.get("title")).append("\n")
                    .append(citation.get("text")).append("\n");
        }
        block.append("公式和答案优先引用上面的原文。原文里没有的数字不要编造。\n");
        return block.toString();
    }

    public void indexQuestion(Question question) {
        if (question == null || !usable(question.getUserId())) {
            return;
        }
        if (question.getContent() == null || question.getContent().isBlank()) {
            return;
        }
        try {
            Map<String, Object> body = new LinkedHashMap<>();
            body.put("user_id", String.valueOf(question.getUserId()));
            body.put("question_id", String.valueOf(question.getId()));
            body.put("content", question.getContent());
            body.put("answer", question.getAiAnswer() == null ? "" : question.getAiAnswer());
            body.put("analysis", question.getAiAnalysis() == null ? "" : question.getAiAnalysis());
            body.put("category", question.getCategory() == null ? "" : question.getCategory());
            body.put("tags", question.getTags() == null ? List.of() : question.getTags());
            body.put("image_url", question.getImageUrl() == null ? "" : question.getImageUrl());
            post("/v1/documents", body, Duration.ofSeconds(40));
        } catch (Exception e) {
            log.warn("题目 {} 写入 RAG 失败：{}", question.getId(), e.getMessage());
        }
    }

    public void deleteQuestion(Long userId, Long questionId) {
        if (questionId == null || !usable(userId)) {
            return;
        }
        try {
            Map<String, Object> body = new LinkedHashMap<>();
            body.put("user_id", String.valueOf(userId));
            body.put("question_id", String.valueOf(questionId));
            send("DELETE", "/v1/documents", body, Duration.ofSeconds(8));
        } catch (Exception e) {
            log.warn("题目 {} 从 RAG 删除失败：{}", questionId, e.getMessage());
        }
    }

    private List<String> textList(JsonNode node) {
        List<String> values = new ArrayList<>();
        if (node != null && node.isArray()) {
            node.forEach(item -> values.add(item.asText("")));
        }
        return values;
    }

    private boolean usable(Long userId) {
        return ragConfig.isEnabled() && userId != null
                && ragConfig.getBaseUrl() != null && !ragConfig.getBaseUrl().isBlank();
    }

    private JsonNode post(String path, Map<String, Object> body, Duration timeout) throws Exception {
        return send("POST", path, body, timeout);
    }

    private JsonNode send(String method, String path, Map<String, Object> body, Duration timeout) throws Exception {
        String base = ragConfig.getBaseUrl().replaceAll("/+$", "");
        HttpRequest request = HttpRequest.newBuilder()
                .uri(URI.create(base + path))
                .timeout(timeout)
                .header("Content-Type", "application/json")
                .header("Authorization", "Bearer " + ragConfig.getToken())
                .method(method, HttpRequest.BodyPublishers.ofString(objectMapper.writeValueAsString(body)))
                .build();
        HttpResponse<String> response = httpClient.send(request, HttpResponse.BodyHandlers.ofString());
        if (response.statusCode() < 200 || response.statusCode() >= 300) {
            log.warn("RAG {} 返回 {}", path, response.statusCode());
            return null;
        }
        if (response.body() == null || response.body().isBlank()) {
            return null;
        }
        return objectMapper.readTree(response.body());
    }
}
