CREATE EXTENSION IF NOT EXISTS vector;

CREATE TABLE app_users (
  id            int PRIMARY KEY,
  username      text UNIQUE NOT NULL,
  password_hash text NOT NULL,
  role          text NOT NULL CHECK (role IN ('employee','manager','hr')),
  dept          text NOT NULL
);

CREATE TABLE employees (
  id            int PRIMARY KEY REFERENCES app_users(id),
  name          text NOT NULL,
  department    text NOT NULL,
  leave_balance int  NOT NULL
);

CREATE TABLE doc_chunks (
  id            bigserial PRIMARY KEY,
  source        text NOT NULL,
  content       text NOT NULL,
  allowed_roles text[] NOT NULL,
  embedding     vector(768) NOT NULL
);

ALTER TABLE employees  ENABLE ROW LEVEL SECURITY;
ALTER TABLE doc_chunks ENABLE ROW LEVEL SECURITY;

CREATE POLICY emp_access ON employees FOR SELECT USING (
  current_setting('app.role', true) = 'hr'
  OR (current_setting('app.role', true) = 'manager'
      AND department = current_setting('app.dept', true))
  OR id = NULLIF(current_setting('app.user_id', true), '')::int
);

CREATE POLICY doc_access ON doc_chunks FOR SELECT USING (
  current_setting('app.role', true) = ANY(allowed_roles)
);

-- The API connects as this limited role, so RLS applies to it.
CREATE ROLE app_user LOGIN PASSWORD 'app_password';
GRANT SELECT ON employees, doc_chunks TO app_user;

-- Login reads one user through this function; app_user cannot list the table.
CREATE FUNCTION get_login(p_username text)
RETURNS TABLE (id int, password_hash text, role text, dept text)
LANGUAGE sql SECURITY DEFINER SET search_path = public AS
$$ SELECT id, password_hash, role, dept FROM app_users WHERE username = p_username $$;

REVOKE ALL ON FUNCTION get_login(text) FROM PUBLIC;
GRANT EXECUTE ON FUNCTION get_login(text) TO app_user;
