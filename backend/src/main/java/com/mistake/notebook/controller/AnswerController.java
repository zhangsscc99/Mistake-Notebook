package com.mistake.notebook.controller;

import com.mistake.notebook.dto.ApiResponse;
import com.mistake.notebook.security.AuthContext;
import com.mistake.notebook.service.AIAnswerService;
import com.mistake.notebook.service.ChatMemoryService;
import com.mistake.notebook.dto.QuestionDTO;
import com.mistake.notebook.service.QuestionService;
import com.mistake.notebook.service.RagClient;
import com.mistake.notebook.service.UserAccountService;
import lombok.RequiredArgsConstructor;
import lombok.extern.slf4j.Slf4j;
import org.springframework.http.HttpStatus;
import org.springframework.http.ResponseEntity;
import org.springframework.web.bind.annotation.*;

import java.util.ArrayList;
import java.util.HashMap;
import java.util.List;
import java.util.Map;

/**
 * AI 答疑控制器（对齐小程序 answer 云函数）
 */
@RestController
@RequestMapping("/answer")
@RequiredArgsConstructor
@Slf4j
@CrossOrigin(origins = {"http://localhost:3060", "http://127.0.0.1:3060", "http://localhost:3000", "http://127.0.0.1:3000", "http://103.146.124.206:3060", "http://103.146.124.206:3000", "*"})
public class AnswerController {

    private final AIAnswerService aiAnswerService;
    private final ChatMemoryService chatMemoryService;
    private final UserAccountService userAccountService;
    private final RagClient ragClient;
    private final QuestionService questionService;

    @PostMapping("/chat")
    public ResponseEntity<ApiResponse<Map<String, Object>>> chat(@RequestBody Map<String, Object> request) {
        try {
            @SuppressWarnings("unchecked")
            List<Map<String, String>> messages = (List<Map<String, String>>) request.get("messages");
            String questionContext = request.get("questionContext") != null
                    ? String.valueOf(request.get("questionContext"))
                    : "";
            String clientId = resolveClientId(request.get("clientId"));
            Long userId = AuthContext.getUserId();
            Map<String, Object> quota = userId == null ? Map.of("allowed", true, "remaining", -1) : userAccountService.consumeChatQuota(userId);
            if (Boolean.FALSE.equals(quota.get("allowed"))) {
                Map<String, Object> data = new HashMap<>();
                data.put("reply", "");
                ApiResponse<Map<String, Object>> body = ApiResponse.error("今日免费对话次数已用完，开通会员可不限量", "QUOTA_EXCEEDED");
                body.setData(data);
                return ResponseEntity.status(429).body(body);
            }

            String memoryBlock = chatMemoryService.buildMemoryBlock(clientId);
            RagClient.Hit hit = ragClient.search(userId, retrievalQuery(messages, questionContext));
            String reply = aiAnswerService.chatReply(messages, questionContext, memoryBlock + ragClient.promptBlock(hit.citations()));

            chatMemoryService.recordTurnAsync(clientId, messages, questionContext);

            Map<String, Object> data = new HashMap<>();
            data.put("reply", reply);
            data.put("remaining", String.valueOf(quota.get("remaining")));
            data.put("isVip", String.valueOf(quota.get("isVip")));
            data.put("citations", hit.citations());
            data.put("trace", hit.trace());
            return ResponseEntity.ok(ApiResponse.success("回复成功", data));
        } catch (Exception e) {
            log.error("AI chat 失败", e);
            return ResponseEntity.status(HttpStatus.INTERNAL_SERVER_ERROR)
                    .body(ApiResponse.error("对话失败：" + e.getMessage()));
        }
    }

    @PostMapping("/similar")
    public ResponseEntity<ApiResponse<Map<String, Object>>> similar(@RequestBody Map<String, Object> request) {
        try {
            Long userId = AuthContext.requireUserId();
            String query = request.get("query") == null ? "" : String.valueOf(request.get("query")).trim();
            RagClient.Hit hit = ragClient.search(userId, query);
            List<Long> ids = new ArrayList<>();
            for (Map<String, Object> citation : hit.citations()) {
                try {
                    ids.add(Long.valueOf(String.valueOf(citation.get("questionId"))));
                } catch (NumberFormatException ignored) {
                    // 引用里没有题号就跳过
                }
            }
            Map<Long, QuestionDTO> byId = new HashMap<>();
            for (QuestionDTO question : questionService.getQuestionsByIds(ids)) {
                byId.put(question.getId(), question);
            }
            List<QuestionDTO> ordered = new ArrayList<>();
            for (Long id : ids) {
                if (byId.containsKey(id) && ordered.stream().noneMatch(item -> item.getId().equals(id))) {
                    ordered.add(byId.get(id));
                }
            }
            Map<String, Object> data = new HashMap<>();
            data.put("questions", ordered);
            data.put("trace", hit.trace());
            return ResponseEntity.ok(ApiResponse.success("检索成功", data));
        } catch (Exception e) {
            log.error("同类题检索失败", e);
            return ResponseEntity.status(HttpStatus.INTERNAL_SERVER_ERROR)
                    .body(ApiResponse.error("检索失败：" + e.getMessage()));
        }
    }

    @GetMapping("/quota")
    public ResponseEntity<ApiResponse<Map<String, Object>>> quota() {
        try {
            return ResponseEntity.ok(ApiResponse.success(userAccountService.chatQuota(AuthContext.requireUserId())));
        } catch (Exception e) {
            log.error("获取对话额度失败", e);
            return ResponseEntity.status(HttpStatus.INTERNAL_SERVER_ERROR)
                    .body(ApiResponse.error("获取额度失败：" + e.getMessage()));
        }
    }

    /**
     * 获取记忆状态（用于个性化问候）
     */
    @GetMapping("/memory-status")
    public ResponseEntity<ApiResponse<Map<String, Object>>> memoryStatus(
            @RequestParam(required = false) String clientId) {
        try {
            ChatMemoryService.MemoryStatus status = chatMemoryService.getStatus(resolveClientId(clientId));
            Map<String, Object> data = new HashMap<>();
            data.put("hasMemory", status.isHasMemory());
            data.put("lastQuestions", status.getLastQuestions());
            data.put("topics", status.getTopics());
            data.put("summary", status.getSummary());
            data.put("profile", status.getProfile());
            data.put("preferences", status.getPreferences());
            data.put("weaknesses", status.getWeaknesses());
            data.put("mistakePatterns", status.getMistakePatterns());
            return ResponseEntity.ok(ApiResponse.success(data));
        } catch (Exception e) {
            log.error("获取记忆状态失败", e);
            return ResponseEntity.status(HttpStatus.INTERNAL_SERVER_ERROR)
                    .body(ApiResponse.error("获取记忆失败：" + e.getMessage()));
        }
    }

    /**
     * 显式总结记忆（对齐小程序 summarize；网页端在离开页面时调用）
     */
    @PostMapping("/summarize")
    public ResponseEntity<ApiResponse<Void>> summarize(@RequestBody Map<String, Object> request) {
        try {
            @SuppressWarnings("unchecked")
            List<Map<String, String>> messages = (List<Map<String, String>>) request.get("messages");
            String questionContext = request.get("questionContext") != null
                    ? String.valueOf(request.get("questionContext"))
                    : "";
            chatMemoryService.persistAsync(resolveClientId(request.get("clientId")), messages, questionContext);
            return ResponseEntity.ok(ApiResponse.<Void>success("已记录", null));
        } catch (Exception e) {
            log.error("总结记忆失败", e);
            return ResponseEntity.status(HttpStatus.INTERNAL_SERVER_ERROR)
                    .body(ApiResponse.error("总结失败：" + e.getMessage()));
        }
    }

    private String retrievalQuery(List<Map<String, String>> messages, String questionContext) {
        String latest = "";
        if (messages != null) {
            for (int i = messages.size() - 1; i >= 0; i--) {
                Map<String, String> message = messages.get(i);
                if (message != null && "user".equals(message.get("role")) && message.get("content") != null) {
                    latest = message.get("content");
                    break;
                }
            }
        }
        if (questionContext == null || questionContext.isBlank()) {
            return latest;
        }
        return latest + "\n" + questionContext;
    }

    private String resolveClientId(Object fallback) {
        Long userId = AuthContext.getUserId();
        if (userId != null) return "web-" + userId;
        return fallback == null ? "" : String.valueOf(fallback);
    }
}
