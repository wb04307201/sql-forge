package cn.wubo.sql.forge;

import lombok.extern.slf4j.Slf4j;
import org.junit.jupiter.api.Test;
import org.junit.jupiter.api.extension.ExtendWith;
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
@ExtendWith(CalciteCondition.class)
public class ApiTemplateSqlCalciteTest {

    @LocalServerPort
    private int port;

    private RestClient newClient(String baseUrl) {
        return RestClient.builder().baseUrl(baseUrl).build();
    }

    @Test
    void test() {
        TemplateSql template = new TemplateSql();
        template.setId("ApiTemplateCalciteTest");
        template.setExecutorName("calcite");
        template.setContext("""
select student.name, sum(score.grade) as grade
from MYSQL.student as student join POSTGRES.score as score on student.id=score.student_id where 1=1
<if test="ids == null || ids.isEmpty()">AND 0=1</if>
<if test="ids != null && !ids.isEmpty()">
<foreach collection="ids" item="id" open="AND student.id IN (" separator="," close=")">#{id}</foreach>
</if>
group by student.name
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
                .uri("/sql/forge/api/template/sql/ApiTemplateCalciteTest")
                .headers(h -> h.set("X-Api-Key", "test-api-key"))
                .body(Map.of("ids", List.of(1, 2, 3, 4, 5, 6, 7)))
                .retrieve()
                .body(List.class);

        assertNotNull(responseExecute);
        assertEquals(7, responseExecute.size());
    }
}
