--
-- PostgreSQL database dump
--

\restrict 2kMepiR4ZMThIGYE57siLzsMSRbYlCYn1Q21aqGfxeLorQTlqgTPdYogp0FIfhd

-- Dumped from database version 16.16 (Ubuntu 16.16-0ubuntu0.24.04.1)
-- Dumped by pg_dump version 16.16 (Ubuntu 16.16-0ubuntu0.24.04.1)

SET statement_timeout = 0;
SET lock_timeout = 0;
SET idle_in_transaction_session_timeout = 0;
SET client_encoding = 'UTF8';
SET standard_conforming_strings = on;
SELECT pg_catalog.set_config('search_path', '', false);
SET check_function_bodies = false;
SET xmloption = content;
SET client_min_messages = warning;
SET row_security = off;

--
-- Name: minibank; Type: SCHEMA; Schema: -; Owner: -
--

CREATE SCHEMA minibank;


SET default_tablespace = '';

SET default_table_access_method = heap;

--
-- Name: accounts; Type: TABLE; Schema: minibank; Owner: -
--

CREATE TABLE minibank.accounts (
    id bigint NOT NULL,
    user_id bigint NOT NULL,
    account_number character varying(20) NOT NULL,
    balance numeric(15,2) DEFAULT 10000.00 NOT NULL,
    created_at timestamp with time zone DEFAULT CURRENT_TIMESTAMP NOT NULL,
    CONSTRAINT positive_balance CHECK ((balance >= (0)::numeric))
);


--
-- Name: accounts_id_seq; Type: SEQUENCE; Schema: minibank; Owner: -
--

ALTER TABLE minibank.accounts ALTER COLUMN id ADD GENERATED ALWAYS AS IDENTITY (
    SEQUENCE NAME minibank.accounts_id_seq
    START WITH 1
    INCREMENT BY 1
    NO MINVALUE
    NO MAXVALUE
    CACHE 1
);


--
-- Name: transactions; Type: TABLE; Schema: minibank; Owner: -
--

CREATE TABLE minibank.transactions (
    id bigint NOT NULL,
    sender_account_id bigint,
    recipient_account_id bigint NOT NULL,
    amount numeric(15,2) NOT NULL,
    created_at timestamp with time zone DEFAULT CURRENT_TIMESTAMP NOT NULL,
    transaction_type character varying(20) DEFAULT 'transfer'::character varying NOT NULL,
    admin_user_id bigint,
    CONSTRAINT different_accounts CHECK ((sender_account_id <> recipient_account_id)),
    CONSTRAINT positive_amount CHECK ((amount > (0)::numeric)),
    CONSTRAINT valid_transaction_actor CHECK (((((transaction_type)::text = 'transfer'::text) AND (sender_account_id IS NOT NULL) AND (admin_user_id IS NULL)) OR (((transaction_type)::text = 'funding'::text) AND (sender_account_id IS NULL) AND (admin_user_id IS NOT NULL)))),
    CONSTRAINT valid_transaction_type CHECK (((transaction_type)::text = ANY ((ARRAY['transfer'::character varying, 'funding'::character varying])::text[])))
);


--
-- Name: transactions_id_seq; Type: SEQUENCE; Schema: minibank; Owner: -
--

ALTER TABLE minibank.transactions ALTER COLUMN id ADD GENERATED ALWAYS AS IDENTITY (
    SEQUENCE NAME minibank.transactions_id_seq
    START WITH 1
    INCREMENT BY 1
    NO MINVALUE
    NO MAXVALUE
    CACHE 1
);


--
-- Name: users; Type: TABLE; Schema: minibank; Owner: -
--

CREATE TABLE minibank.users (
    id bigint NOT NULL,
    first_name character varying(50) NOT NULL,
    last_name character varying(50) NOT NULL,
    email character varying(255) NOT NULL,
    password_hash text NOT NULL,
    created_at timestamp with time zone DEFAULT CURRENT_TIMESTAMP NOT NULL,
    role character varying(20) DEFAULT 'user'::character varying NOT NULL
);


--
-- Name: users_id_seq; Type: SEQUENCE; Schema: minibank; Owner: -
--

ALTER TABLE minibank.users ALTER COLUMN id ADD GENERATED ALWAYS AS IDENTITY (
    SEQUENCE NAME minibank.users_id_seq
    START WITH 1
    INCREMENT BY 1
    NO MINVALUE
    NO MAXVALUE
    CACHE 1
);


--
-- Name: accounts accounts_account_number_key; Type: CONSTRAINT; Schema: minibank; Owner: -
--

ALTER TABLE ONLY minibank.accounts
    ADD CONSTRAINT accounts_account_number_key UNIQUE (account_number);


--
-- Name: accounts accounts_pkey; Type: CONSTRAINT; Schema: minibank; Owner: -
--

ALTER TABLE ONLY minibank.accounts
    ADD CONSTRAINT accounts_pkey PRIMARY KEY (id);


--
-- Name: accounts accounts_user_id_key; Type: CONSTRAINT; Schema: minibank; Owner: -
--

ALTER TABLE ONLY minibank.accounts
    ADD CONSTRAINT accounts_user_id_key UNIQUE (user_id);


--
-- Name: transactions transactions_pkey; Type: CONSTRAINT; Schema: minibank; Owner: -
--

ALTER TABLE ONLY minibank.transactions
    ADD CONSTRAINT transactions_pkey PRIMARY KEY (id);


--
-- Name: users users_email_key; Type: CONSTRAINT; Schema: minibank; Owner: -
--

ALTER TABLE ONLY minibank.users
    ADD CONSTRAINT users_email_key UNIQUE (email);


--
-- Name: users users_pkey; Type: CONSTRAINT; Schema: minibank; Owner: -
--

ALTER TABLE ONLY minibank.users
    ADD CONSTRAINT users_pkey PRIMARY KEY (id);


--
-- Name: transactions fk_recipient; Type: FK CONSTRAINT; Schema: minibank; Owner: -
--

ALTER TABLE ONLY minibank.transactions
    ADD CONSTRAINT fk_recipient FOREIGN KEY (recipient_account_id) REFERENCES minibank.accounts(id);


--
-- Name: transactions fk_sender; Type: FK CONSTRAINT; Schema: minibank; Owner: -
--

ALTER TABLE ONLY minibank.transactions
    ADD CONSTRAINT fk_sender FOREIGN KEY (sender_account_id) REFERENCES minibank.accounts(id);


--
-- Name: accounts fk_user; Type: FK CONSTRAINT; Schema: minibank; Owner: -
--

ALTER TABLE ONLY minibank.accounts
    ADD CONSTRAINT fk_user FOREIGN KEY (user_id) REFERENCES minibank.users(id);


--
-- Name: transactions transactions_admin_user_id_fkey; Type: FK CONSTRAINT; Schema: minibank; Owner: -
--

ALTER TABLE ONLY minibank.transactions
    ADD CONSTRAINT transactions_admin_user_id_fkey FOREIGN KEY (admin_user_id) REFERENCES minibank.users(id);


--
-- PostgreSQL database dump complete
--

\unrestrict 2kMepiR4ZMThIGYE57siLzsMSRbYlCYn1Q21aqGfxeLorQTlqgTPdYogp0FIfhd

