package demo;

import javax.security.sasl.AuthenticationException;
import org.apache.hive.service.auth.PasswdAuthenticationProvider;

public class SimpleAuth implements PasswdAuthenticationProvider {

    private static final String USER = "spark";
    private static final String PASS = "spark123";

    @Override
    public void Authenticate(String user, String password) throws AuthenticationException {
        if (!USER.equals(user) || !PASS.equals(password)) {
            throw new AuthenticationException("用户名或密码错误");
        }
    }
}
