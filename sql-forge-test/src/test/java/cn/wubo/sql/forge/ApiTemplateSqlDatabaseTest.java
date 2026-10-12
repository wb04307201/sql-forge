package cn.wubo.sql.forge;

import lombok.extern.slf4j.Slf4j;
import org.junit.jupiter.api.Test;
import org.springframework.boot.test.context.SpringBootTest;
import org.springframework.boot.test.web.server.LocalServerPort;
import org.springframework.http.HttpHeaders;
import org.springframework.test.context.ActiveProfiles;
import org.springframework.web.client.RestClient;

import java.util.List;
import java.util.Map;

import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.junit.jupiter.api.Assertions.assertNotNull;

@Slf4j
@SpringBootTest(webEnvironment = SpringBootTest.WebEnvironment.RANDOM_PORT)
@ActiveProfiles("test")
public class ApiTemplateSqlDatabaseTest {

    @LocalServerPort
    private int port;

    private RestClient newClient(String baseUrl) {
        return RestClient.builder().baseUrl(baseUrl).build();
    }

    @Test
    void test() {
        TemplateSql template = new TemplateSql();
        template.setId("ApiTemplateDatabaseTest");
        template.setExecutorName("database");
        template.setContext("""
SELECT * FROM users WHERE 1=1
<if test="name != null && name != ''"> AND username = #{name}</if>
<if test="ids != null && !ids.isEmpty()"><foreach collection="ids" item="id" open=" AND id IN (" separator="," close=")">#{id}</foreach></if>
<if test="(name == null || name == '') && (ids == null || ids.isEmpty()) "> AND 0=1</if>
""");

        String baseUrl = "http://localhost:" + port;
        RestClient restClient = newClient(baseUrl);

        // 创建带请求头的 PUT 请求
        HttpHeaders headers = new HttpHeaders();
        headers.set("Content-Type", "application/json");
        headers.set("X-Request-Source", "test");
        headers.set("X-Api-Key", "test-api-key");

        Boolean responsePut = restClient.put()
                .uri("/sql/forge/api/template/sql")
                .headers(h -> h.addAll(headers))
                .body(template)
                .retrieve()
                .body(Boolean.class);

        assertEquals(Boolean.TRUE, responsePut);

        List responseExecute = restClient.post()
                .uri("/sql/forge/api/template/sql/ApiTemplateDatabaseTest")
                .headers(h -> h.set("X-Api-Key", "test-api-key"))
                .body(Map.of("name", "alice", "ids", List.of(
                        "550e8400-e29b-41d4-a716-446655440000",
                        "550e8400-e29b-41d4-a716-446655440001",
                        "550e8400-e29b-41d4-a716-446655440002"
                )))
                .retrieve()
                .body(List.class);

        assertNotNull(responseExecute);
        assertEquals(1, responseExecute.size());
    }
}
