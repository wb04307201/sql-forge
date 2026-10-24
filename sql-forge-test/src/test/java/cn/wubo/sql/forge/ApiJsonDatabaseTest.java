package cn.wubo.sql.forge;

import cn.wubo.sql.forge.enums.ConditionType;
import cn.wubo.sql.forge.enums.JoinType;
import cn.wubo.sql.forge.record.*;
import cn.wubo.sql.forge.record.base.Join;
import cn.wubo.sql.forge.record.base.Page;
import cn.wubo.sql.forge.record.base.Where;
import lombok.extern.slf4j.Slf4j;
import org.junit.jupiter.api.Test;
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
public class ApiJsonDatabaseTest {

    @LocalServerPort
    private int port;

    private RestClient newClient(String baseUrl) {
        return RestClient.builder().baseUrl(baseUrl).build();
    }

    @Test
    void testSelect() {
        Select select = new Select(
                List.of(
                        "orders.id AS order_id",
                        "users.username",
                        "products.name AS product_name",
                        "products.price",
                        "orders.quantity",
                        "(products.price * orders.quantity) AS total"
                ),
                null,
                new ArrayList<>() {{
                    add(new Join(JoinType.INNER_JOIN, "users","orders.user_id = users.id"));
                    add(new Join(JoinType.INNER_JOIN, "products","orders.product_id = products.id"));
                }},
                null,
                null,
                false
        );


        String baseUrl = "http://localhost:" + port;
        RestClient restClient = newClient(baseUrl);
        List response = restClient.post()
                .uri("/sql/forge/api/json/select/orders")
                .header("X-Api-Key", "test-api-key")
                .body(select)
                .retrieve()
                .body(List.class);

        assertNotEquals(null, response);
        assertEquals(4, response.size());
    }

    @Test
    void testSelectPage() {
        SelectPage select = new SelectPage(
                List.of(
                        "orders.id AS order_id",
                        "users.username",
                        "products.name AS product_name",
                        "products.price",
                        "orders.quantity",
                        "(products.price * orders.quantity) AS total"
                ),
                null,
                new Page(0,2),
                new ArrayList<>() {{
                    add(new Join(JoinType.INNER_JOIN, "users","orders.user_id = users.id"));
                    add(new Join(JoinType.INNER_JOIN, "products","orders.product_id = products.id"));
                }},
                null,
                false
        );


        String baseUrl = "http://localhost:" + port;
        RestClient restClient = newClient(baseUrl);
        SelectPageResult response = restClient.post()
                .uri("/sql/forge/api/json/selectPage/orders")
                .header("X-Api-Key", "test-api-key")
                .body(select)
                .retrieve()
                .body(SelectPageResult.class);

        assertNotEquals(null, response);
        assertEquals(2, response.rows().size());
    }

    @Test
    void test() {
        String id = UUID.randomUUID().toString();
        List<Where> wheres = new ArrayList<>() {{
            add(new Where("id", ConditionType.EQ, id));
        }};
        Insert insert = new Insert(
                new HashMap<>() {{
                    put("id", id);
                    put("username", "wb04307201");
                    put("email", "wb04307201@gitee.com");
                }},
                new Select(
                        null,
                        wheres,
                        null,
                        null,
                        null,
                        false
                )
        );

        String baseUrl = "http://localhost:" + port;
        RestClient restClient = newClient(baseUrl);
        List response = restClient.post()
                .uri("/sql/forge/api/json/insert/users")
                .header("X-Api-Key", "test-api-key")
                .body(insert)
                .retrieve()
                .body(List.class);

        assertEquals(1, response.size());
        assertEquals(id, ((Map<String, Object>)response.get(0)).get("ID"));
        assertEquals("wb04307201@gitee.com", ((Map<String, Object>)response.get(0)).get("EMAIL"));

        Update update = new Update(
                new HashMap<>() {{
                    put("email", "wb04307201@github.com");
                }},
                wheres,
                new Select(
                        null,
                        wheres,
                        null,
                        null,
                        null,
                        false
                )
        );

        response = restClient.post()
                .uri("/sql/forge/api/json/update/users")
                .header("X-Api-Key", "test-api-key")
                .body(update)
                .retrieve()
                .body(List.class);

        assertEquals(1, response.size());
        assertEquals(id, ((Map<String, Object>)response.get(0)).get("ID"));
        assertEquals("wb04307201@github.com", ((Map<String, Object>)response.get(0)).get("EMAIL"));

        Delete delete = new Delete(
                wheres,
                new Select(
                        null,
                        wheres,
                        null,
                        null,
                        null,
                        false
                )
        );

        response = restClient.post()
                .uri("/sql/forge/api/json/delete/users")
                .header("X-Api-Key", "test-api-key")
                .body(delete)
                .retrieve()
                .body(List.class);

        assertEquals(0, response.size());
    }
}
