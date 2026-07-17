package com.project.bootcamp.exceptions;

import org.springframework.http.HttpStatus;
import org.springframework.http.ResponseEntity;
import org.springframework.web.bind.annotation.ControllerAdvice;
import org.springframework.web.bind.annotation.ExceptionHandler;
import org.springframework.web.servlet.mvc.method.annotation.ResponseEntityExceptionHandler;

@ControllerAdvice
public class ExceptionsHandler extends ResponseEntityExceptionHandler {

   @ExceptionHandler(BusinessException.class)
    protected ResponseEntity<ExceptionResponse> handleSecurity(BusinessException e){
    return buildResponse(HttpStatus.UNPROCESSABLE_ENTITY, e);

    }

    @ExceptionHandler(NotFoundException.class)
    protected ResponseEntity<ExceptionResponse> handleSecurity(NotFoundException e){
        return buildResponse(HttpStatus.NOT_FOUND, e);

    }

    private ResponseEntity<ExceptionResponse> buildResponse(HttpStatus status, RuntimeException e){
        return ResponseEntity.status(status).body(new ExceptionResponse(e.getMessage()));
    }
}
