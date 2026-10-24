package cn.wubo.sql.forge;

import cn.wubo.sql.forge.enums.ConditionType;
import cn.wubo.sql.forge.enums.JoinType;
import cn.wubo.sql.forge.map.RowMap;
import cn.wubo.sql.forge.record.*;
import cn.wubo.sql.forge.record.base.Join;
import cn.wubo.sql.forge.record.base.Page;
import cn.wubo.sql.forge.record.base.Where;
import lombok.extern.slf4j.Slf4j;
import org.junit.jupiter.api.BeforeAll;
import org.junit.jupiter.api.Test;
import org.junit.jupiter.api.extension.ExtendWith;
import org.springframework.boot.test.context.SpringBootTest;
import org.springframework.boot.test.web.server.LocalServerPort;
import org.springframework.test.context.ActiveProfiles;
import org.springframework.web.client.RestClient;

import java.util.*;

import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.junit.jupiter.api.Assertions.assertNotEquals;

@Slf4j
@SpringBootTest(webEnvironment = SpringBootTest.WebEnvironment.RANDOM_PORT)
@ActiveProfiles("test")
@ExtendWith(CalciteCondition.class)
public class ApiJsonCalciteTest {

    @LocalServerPort
    private int port;

    private RestClient newClient(String baseUrl) {
        return RestClient.builder().baseUrl(baseUrl).build();
    }

    private static <T> T restClientPost(RestClient client, String uri, Object body, Class<T> responseType) {
        return client.post().uri(uri).body(body).retrieve().body(responseType);
    }

    @BeforeAll
    static void setUp() {
        CalciteHelp.init();
    }

    @Test
    void testSelect() {
        Select select = new Select(
                List.of(
                        "student.name",
                        "sum(score.grade) as grade"
                ),
                new ArrayList<>(){{
                    add(new Where("student.id", ConditionType.GT, 0));
                }},
                new ArrayList<>() {{
                    add(new Join(JoinType.JOIN, "POSTGRES.score as score", "student.id=score.student_id"));
                }},
                null,
                new ArrayList<>(){{
                    add("student.name");
                }},
                false
        );


        String baseUrl = "http://localhost:" + port;
        RestClient restClient = newClient(baseUrl);
        List response = restClientPost(restClient,
                "/sql/forge/api/json/select/MYSQL.student as student?executorName=calcite",
                select,
                List.class);

        assertNotEquals(null, response);
        assertEquals(7, response.size());
    }
}
