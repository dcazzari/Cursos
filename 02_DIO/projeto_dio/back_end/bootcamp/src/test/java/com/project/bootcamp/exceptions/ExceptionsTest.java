package com.project.bootcamp.exceptions;

import com.project.bootcamp.util.MessageUtils;
import org.junit.jupiter.api.Test;
import org.springframework.http.HttpStatus;
import org.springframework.http.ResponseEntity;

import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.junit.jupiter.api.Assertions.assertNotNull;
import static org.junit.jupiter.api.Assertions.assertTrue;

class ExceptionsTest {

    @Test
    void businessExceptionShouldKeepProvidedMessage() {
        BusinessException ex = new BusinessException("boom");

        assertEquals("boom", ex.getMessage());
        assertTrue(ex instanceof RuntimeException);
    }

    @Test
    void notFoundExceptionShouldUseDefaultMessage() {
        NotFoundException ex = new NotFoundException();

        assertEquals(MessageUtils.NO_RECORDS_FOUND, ex.getMessage());
        assertTrue(ex instanceof RuntimeException);
    }

    @Test
    void exceptionResponseShouldExposeMessage() {
        ExceptionResponse response = new ExceptionResponse("details");

        assertEquals("details", response.getMessage());
    }

    @Test
    void handlerShouldReturnUnprocessableEntityForBusinessException() {
        ExceptionsHandler handler = new ExceptionsHandler();

        ResponseEntity<ExceptionResponse> response = handler.handleSecurity(new BusinessException("invalid"));

        assertEquals(HttpStatus.UNPROCESSABLE_ENTITY, response.getStatusCode());
        assertNotNull(response.getBody());
        assertEquals("invalid", response.getBody().getMessage());
    }

    @Test
    void handlerShouldReturnNotFoundForNotFoundException() {
        ExceptionsHandler handler = new ExceptionsHandler();

        ResponseEntity<ExceptionResponse> response = handler.handleSecurity(new NotFoundException());

        assertEquals(HttpStatus.NOT_FOUND, response.getStatusCode());
        assertNotNull(response.getBody());
        assertEquals(MessageUtils.NO_RECORDS_FOUND, response.getBody().getMessage());
    }
}
