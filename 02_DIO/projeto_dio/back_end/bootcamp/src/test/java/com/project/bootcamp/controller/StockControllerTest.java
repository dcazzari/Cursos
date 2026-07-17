package com.project.bootcamp.controller;

import com.project.bootcamp.model.dto.StockDTO;
import com.project.bootcamp.service.StockService;
import org.junit.jupiter.api.BeforeEach;
import org.junit.jupiter.api.Test;
import org.junit.jupiter.api.extension.ExtendWith;
import org.mockito.InjectMocks;
import org.mockito.Mock;
import org.mockito.junit.jupiter.MockitoExtension;
import org.springframework.http.HttpStatus;
import org.springframework.http.ResponseEntity;

import java.util.Collections;
import java.util.List;

import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.junit.jupiter.api.Assertions.assertSame;
import static org.mockito.Mockito.verify;
import static org.mockito.Mockito.when;

@ExtendWith(MockitoExtension.class)
class StockControllerTest {

    @Mock
    private StockService service;

    @InjectMocks
    private StockController controller;

    private StockDTO dto;

    @BeforeEach
    void setUp() {
        dto = new StockDTO();
        dto.setId(1L);
        dto.setName("PETR4");
    }

    @Test
    void saveShouldReturnOkWithServiceResult() {
        when(service.save(dto)).thenReturn(dto);

        ResponseEntity<StockDTO> response = controller.save(dto);

        assertEquals(HttpStatus.OK, response.getStatusCode());
        assertSame(dto, response.getBody());
    }

    @Test
    void updateShouldReturnOkWithServiceResult() {
        when(service.update(dto)).thenReturn(dto);

        ResponseEntity<StockDTO> response = controller.update(dto);

        assertEquals(HttpStatus.OK, response.getStatusCode());
        assertSame(dto, response.getBody());
    }

    @Test
    void findAllShouldReturnOkWithServiceResult() {
        List<StockDTO> dtos = Collections.singletonList(dto);
        when(service.findAll()).thenReturn(dtos);

        ResponseEntity<List<StockDTO>> response = controller.findAll();

        assertEquals(HttpStatus.OK, response.getStatusCode());
        assertSame(dtos, response.getBody());
    }

    @Test
    void findByIdShouldReturnOkWithServiceResult() {
        when(service.findById(1L)).thenReturn(dto);

        ResponseEntity<StockDTO> response = controller.findById(1L);

        assertEquals(HttpStatus.OK, response.getStatusCode());
        assertSame(dto, response.getBody());
    }

    @Test
    void deleteShouldReturnOkAndDelegateToService() {
        when(service.delete(1L)).thenReturn(dto);

        ResponseEntity<StockDTO> response = controller.delete(1L);

        assertEquals(HttpStatus.OK, response.getStatusCode());
        assertSame(dto, response.getBody());
        verify(service).delete(1L);
    }

    @Test
    void findTodayShouldReturnOkWithServiceResult() {
        List<StockDTO> dtos = Collections.singletonList(dto);
        when(service.findByToday()).thenReturn(dtos);

        ResponseEntity<List<StockDTO>> response = controller.findToday();

        assertEquals(HttpStatus.OK, response.getStatusCode());
        assertSame(dtos, response.getBody());
    }
}
