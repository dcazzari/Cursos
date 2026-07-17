package com.project.bootcamp.util;

import org.junit.jupiter.api.Test;

import static org.junit.jupiter.api.Assertions.assertEquals;

class MessageUtilsTest {

    @Test
    void constantsShouldExposeExpectedMessages() {
        assertEquals("Stock already exists in the database", MessageUtils.STOCK_ALREADY_EXISTS);
        assertEquals("No records found", MessageUtils.NO_RECORDS_FOUND);
    }
}
